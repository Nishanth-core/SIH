from collections import defaultdict

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.competency import Competency, JobRole, RoleCompetencyTarget, UserCompetency
from app.models.user import User
from app.schemas.competency import AssessRequest, GapResponse, SkillGapItem

DEFAULT_JOB_ROLE = "Statistical Officer"


def gap_priority(gap: int) -> str:
    if gap >= 2:
        return "high"
    if gap == 1:
        return "medium"
    return "none"


def compute_gap(current_level: int, target_level: int) -> int:
    return max(0, int(target_level) - int(current_level))


def overall_competency(items: list[SkillGapItem]) -> int:
    if not items:
        return 0
    ratios = [min(item.current_level / max(item.target_level, 1), 1.0) for item in items]
    return round(100 * sum(ratios) / len(ratios))


def group_by_domain(items: list[SkillGapItem]) -> dict[str, list[SkillGapItem]]:
    grouped: dict[str, list[SkillGapItem]] = defaultdict(list)
    for item in items:
        grouped[item.domain].append(item)
    return dict(grouped)


async def _resolve_job_role(db: AsyncSession, name: str | None) -> JobRole | None:
    if name:
        role = await db.scalar(select(JobRole).where(JobRole.name.ilike(name.strip())))
        if role:
            return role
    return await db.scalar(select(JobRole).where(JobRole.name == DEFAULT_JOB_ROLE))


async def assess_user(db: AsyncSession, user: User, payload: AssessRequest) -> GapResponse:
    if payload.designation is not None:
        user.designation = payload.designation
    if payload.department is not None:
        user.department = payload.department
    if payload.experience_years is not None:
        user.experience_years = payload.experience_years
    if payload.education is not None:
        user.education = payload.education

    role_name = payload.job_role or user.designation
    job_role = await _resolve_job_role(db, role_name)
    if job_role:
        user.job_role_id = job_role.id
        if not user.designation:
            user.designation = job_role.name

    targets = []
    if job_role:
        targets = (
            await db.execute(
                select(RoleCompetencyTarget)
                .options(selectinload(RoleCompetencyTarget.competency))
                .where(RoleCompetencyTarget.job_role_id == job_role.id)
            )
        ).scalars().all()

    comps = (await db.execute(select(Competency))).scalars().all()
    by_name = {c.name.lower(): c for c in comps}

    existing = (
        await db.execute(select(UserCompetency).where(UserCompetency.user_id == user.id))
    ).scalars().all()
    existing_by_cid = {uc.competency_id: uc for uc in existing}

    skill_lookup = {k.lower(): max(0, min(5, int(v))) for k, v in payload.skills.items()}

    for target in targets:
        comp = target.competency
        current = skill_lookup.get(comp.name.lower(), 1)
        gap = compute_gap(current, target.target_level)
        row = existing_by_cid.get(comp.id)
        if row:
            row.current_level = current
            row.target_level = target.target_level
            row.gap = gap
        else:
            db.add(
                UserCompetency(
                    user_id=user.id,
                    competency_id=comp.id,
                    current_level=current,
                    target_level=target.target_level,
                    gap=gap,
                )
            )

    for skill_name, level in skill_lookup.items():
        if any(t.competency.name.lower() == skill_name for t in targets if t.competency):
            continue
        comp = by_name.get(skill_name)
        if not comp:
            continue
        target_level = 3
        gap = compute_gap(level, target_level)
        row = existing_by_cid.get(comp.id)
        if row:
            row.current_level = level
            row.target_level = target_level
            row.gap = gap
        else:
            db.add(
                UserCompetency(
                    user_id=user.id,
                    competency_id=comp.id,
                    current_level=level,
                    target_level=target_level,
                    gap=gap,
                )
            )

    await db.commit()
    return await get_gaps(db, user)


async def get_gaps(db: AsyncSession, user: User) -> GapResponse:
    rows = (
        await db.execute(
            select(UserCompetency)
            .options(selectinload(UserCompetency.competency))
            .where(UserCompetency.user_id == user.id)
        )
    ).scalars().all()

    items = [
        SkillGapItem(
            competency=uc.competency.name if uc.competency else "Unknown",
            domain=uc.competency.domain if uc.competency else "",
            current_level=uc.current_level,
            target_level=uc.target_level,
            gap=uc.gap,
            priority=gap_priority(uc.gap),
        )
        for uc in rows
    ]
    items.sort(key=lambda x: (-x.gap, x.competency))

    job_role = None
    if user.job_role_id:
        job_role = await db.scalar(select(JobRole).where(JobRole.id == user.job_role_id))

    return GapResponse(
        overall_competency=overall_competency(items),
        job_role=job_role.name if job_role else user.designation,
        skill_gaps=items,
        by_domain=group_by_domain(items),
        profile={
            "name": user.name,
            "designation": user.designation,
            "department": user.department,
            "experience_years": user.experience_years,
            "education": user.education,
        },
    )
