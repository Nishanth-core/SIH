import json
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.models.competency import Competency, RoleTarget
from app.models.course import Course, CourseCompetency
from app.models.user import User
from app.schemas.competency import AssessRequest
from app.services.competency_service import assess_user
from app.services.embedding_service import embed_texts

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"


async def seed_if_empty(db: AsyncSession) -> None:
    existing = await db.scalar(select(Competency).limit(1))
    if existing:
        return

    comps = json.loads((DATA / "competencies.json").read_text(encoding="utf-8"))
    name_to_id: dict[str, str] = {}
    for row in comps:
        c = Competency(name=row["name"], domain=row["domain"], description=row.get("description", ""))
        db.add(c)
        await db.flush()
        name_to_id[c.name] = c.id

    targets = json.loads((DATA / "role_targets.json").read_text(encoding="utf-8"))
    for role, mapping in targets.items():
        for cname, level in mapping.items():
            cid = name_to_id.get(cname)
            if not cid:
                continue
            db.add(RoleTarget(role_name=role, competency_id=cid, target_level=int(level)))

    courses = json.loads((DATA / "courses.json").read_text(encoding="utf-8"))
    texts = [f"{c['title']}. {c['description']}" for c in courses]
    vectors = await embed_texts(texts, input_type="search_document")
    for row, vec in zip(courses, vectors):
        course = Course(
            external_id=row["external_id"],
            title=row["title"],
            description=row["description"],
            provider=row.get("provider", "iGOT Karmayogi"),
            url=row.get("url", "https://igotkarmayogi.gov.in/"),
            difficulty=row.get("difficulty", "Intermediate"),
            duration_hours=row.get("duration_hours", 4),
            category=row.get("category", "Official Statistics"),
            tags=row.get("tags", []),
            embedding=vec,
        )
        db.add(course)
        await db.flush()
        for cname in row.get("competencies", []):
            cid = name_to_id.get(cname)
            if cid:
                db.add(CourseCompetency(course_id=course.id, competency_id=cid))

    admin = User(
        email="admin@nso.gov.in",
        password_hash=hash_password("admin123"),
        name="NSO Administrator",
        designation="Deputy Director",
        department="MoSPI",
        job_role="Assistant Director",
        role="admin",
        career_goal="Assistant Director",
    )
    demo = User(
        email="arjun.sharma@example.com",
        password_hash=hash_password("password123"),
        name="Arjun Sharma",
        designation="Statistical Officer",
        department="National Statistical Office",
        job_role="Statistical Officer",
        experience_years=6,
        education="M.Stat",
        career_goal="Statistical Officer",
        current_level="Intermediate",
        role="learner",
    )
    db.add(admin)
    db.add(demo)
    await db.commit()

    await assess_user(
        db,
        demo,
        AssessRequest(
            designation="Statistical Officer",
            department="National Statistical Office",
            job_role="Statistical Officer",
            experience_years=6,
            education="M.Stat",
            skills={"Python": 2, "SQL": 3, "Sampling": 4, "AI/ML": 1, "Survey Design": 3, "Ethics": 4},
        ),
    )
