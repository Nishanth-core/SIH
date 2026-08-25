import json
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.competency import Competency, JobRole, RoleCompetencyTarget
from app.models.course import Course, CourseLevel, CourseProvider, CourseType
from app.models.course_competency import CourseCompetency

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"


async def seed_competency_framework(db: AsyncSession) -> None:
    existing = await db.scalar(select(Competency).limit(1))
    if existing:
        return

    competencies = json.loads((DATA / "competencies.json").read_text(encoding="utf-8"))
    name_to_id: dict[str, object] = {}
    for row in competencies:
        item = Competency(
            name=row["name"],
            domain=row["domain"],
            description=row.get("description", ""),
        )
        db.add(item)
        await db.flush()
        name_to_id[item.name] = item.id

    roles = json.loads((DATA / "roles.json").read_text(encoding="utf-8"))
    role_ids: dict[str, object] = {}
    for row in roles:
        role = JobRole(name=row["name"], description=row.get("description", ""))
        db.add(role)
        await db.flush()
        role_ids[role.name] = role.id

    targets = json.loads((DATA / "role_targets.json").read_text(encoding="utf-8"))
    for role_name, mapping in targets.items():
        role_id = role_ids.get(role_name)
        if not role_id:
            continue
        for competency_name, level in mapping.items():
            competency_id = name_to_id.get(competency_name)
            if not competency_id:
                continue
            db.add(
                RoleCompetencyTarget(
                    job_role_id=role_id,
                    competency_id=competency_id,
                    target_level=int(level),
                )
            )

    await db.commit()


async def seed_course_catalogue(db: AsyncSession) -> None:
    existing = await db.scalar(select(Course).limit(1))
    if existing:
        return

    comps = (await db.execute(select(Competency))).scalars().all()
    by_name = {c.name.lower(): c for c in comps}
    rows = json.loads((DATA / "courses.json").read_text(encoding="utf-8"))
    for item in rows:
        course = Course(
            external_id=item.get("external_id"),
            title=item["title"],
            description=item.get("description"),
            provider=CourseProvider(item["provider"]),
            course_type=CourseType(item.get("course_type", "course")),
            level=CourseLevel(item.get("level", "beginner")),
            duration_hours=item.get("duration_hours"),
            language=item.get("language", "English"),
            department=item.get("department"),
            url=item.get("url"),
            thumbnail_url=item.get("thumbnail_url"),
        )
        db.add(course)
        await db.flush()
        for mapping in item.get("competencies", []):
            competency = by_name.get(str(mapping.get("name", "")).lower())
            if not competency:
                continue
            db.add(
                CourseCompetency(
                    course_id=course.id,
                    competency_id=competency.id,
                    target_level=int(mapping.get("target_level", 3)),
                    relevance_score=float(mapping.get("relevance_score", 1.0)),
                )
            )
    await db.commit()
