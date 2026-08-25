from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.competency import Competency, RoleTarget, UserCompetency
from app.models.user import User
from app.schemas.competency import AssessRequest, GapResponse, SkillGapItem

DEFAULT_ROLE = "Statistical Officer"


def _priority(gap: int) -> str:
    if gap >= 2:
        return "high"
    if gap == 1:
        return "medium"
    return "none"


async def _role_targets(db: AsyncSession, role_name: str) -> dict[str, int]:
    rows = (
        await db.execute(
            select(RoleTarget, Competency)
            .join(Competency, RoleTarget.competency_id == Competency.id)
            .where(RoleTarget.role_name == role_name)
        )
    ).all()
    if not rows:
        rows = (
            await db.execute(
                select(RoleTarget, Competency)
                .join(Competency, RoleTarget.competency_id == Competency.id)
                .where(RoleTarget.role_name == DEFAULT_ROLE)
            )
        ).all()
    return {comp.name: rt.target_level for rt, comp in rows}


async def assess_user(db: AsyncSession, user: User, payload: AssessRequest) -> GapResponse:
    if payload.designation is not None:
        user.designation = payload.designation
    if payload.department is not None:
        user.department = payload.department
    if payload.job_role is not None:
        user.job_role = payload.job_role
        user.career_goal = payload.job_role
    if payload.experience_years is not None:
        user.experience_years = payload.experience_years
    if payload.education is not None:
        user.education = payload.education

    role = payload.job_role or payload.designation or user.job_role or user.designation or DEFAULT_ROLE
    targets = await _role_targets(db, role)
    comps = (await db.execute(select(Competency))).scalars().all()
    by_name = {c.name.lower(): c for c in comps}

    existing = (
        await db.execute(select(UserCompetency).where(UserCompetency.user_id == user.id))
    ).scalars().all()
    existing_by_cid = {uc.competency_id: uc for uc in existing}

    for name, target in targets.items():
        comp = by_name.get(name.lower())
        if not comp:
            continue
        current = int(payload.skills.get(name, payload.skills.get(name.lower(), 1)))
        current = max(0, min(5, current))
        gap = max(0, target - current)
        uc = existing_by_cid.get(comp.id)
        if uc:
            uc.current_level = current
            uc.target_level = target
            uc.gap = gap
        else:
            db.add(
                UserCompetency(
                    user_id=user.id,
                    competency_id=comp.id,
                    current_level=current,
                    target_level=target,
                    gap=gap,
                )
            )

    # extra skills not in role template
    for skill_name, level in payload.skills.items():
        if skill_name.lower() in {k.lower() for k in targets}:
            continue
        comp = by_name.get(skill_name.lower())
        if not comp:
            continue
        current = max(0, min(5, int(level)))
        target = 3
        gap = max(0, target - current)
        uc = existing_by_cid.get(comp.id)
        if uc:
            uc.current_level = current
            uc.target_level = target
            uc.gap = gap
        else:
            db.add(
                UserCompetency(
                    user_id=user.id,
                    competency_id=comp.id,
                    current_level=current,
                    target_level=target,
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

    items: list[SkillGapItem] = []
    ratios: list[float] = []
    for uc in rows:
        name = uc.competency.name if uc.competency else "Unknown"
        domain = uc.competency.domain if uc.competency else ""
        target = max(uc.target_level, 1)
        ratios.append(min(uc.current_level / target, 1.0))
        items.append(
            SkillGapItem(
                competency=name,
                domain=domain,
                current_level=uc.current_level,
                target_level=uc.target_level,
                gap=uc.gap,
                priority=_priority(uc.gap),
            )
        )
    items.sort(key=lambda x: (-x.gap, x.competency))
    overall = round(100 * (sum(ratios) / len(ratios))) if ratios else 0
    return GapResponse(
        overall_competency=overall,
        skill_gaps=items,
        profile={
            "name": user.name,
            "designation": user.designation,
            "department": user.department,
            "job_role": user.job_role,
            "experience_years": user.experience_years,
            "education": user.education,
        },
    )
