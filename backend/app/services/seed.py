import csv
import json
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.competency import Competency, JobRole, RoleCompetencyTarget
from app.models.course import Course, CourseLevel, CourseProvider, CourseType
from app.models.course_competency import CourseCompetency
from app.services.embedding_service import EmbeddingService

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
DATASET_DIR = ROOT.parent / "dataset"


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


def load_course_rows_from_csv(path: str | Path) -> list[dict]:
    csv_path = Path(path)
    if not csv_path.exists():
        return []

    rows: list[dict] = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        for raw in reader:
            if not raw:
                continue
            normalized = {str(key).strip(): (str(value).strip() if isinstance(value, str) else value) for key, value in raw.items() if key is not None}
            external_id = normalized.get("course_id") or normalized.get("external_id") or normalized.get("id")
            title = (normalized.get("title") or "").strip()
            if not external_id or not title:
                continue
            description = (normalized.get("description") or "").strip()
            department = (normalized.get("domain") or normalized.get("department") or normalized.get("category") or "").strip()
            url = (normalized.get("course_url") or normalized.get("url") or normalized.get("course_url") or "").strip()
            rows.append(
                {
                    "external_id": str(external_id),
                    "title": title,
                    "description": description,
                    "department": department,
                    "url": url,
                    "provider": "igot",
                    "course_type": "course",
                    "level": "beginner",
                    "language": "English",
                    "duration_hours": None,
                    "thumbnail_url": None,
                    "competencies": [],
                }
            )
    return rows


async def sync_course_embeddings(db: AsyncSession) -> int:
    rows = (await db.execute(select(Course).where(Course.embedding.is_(None), Course.is_active.is_(True)))).scalars().all()
    if not rows:
        return 0

    service = EmbeddingService()
    for course in rows:
        text = " ".join(part for part in [course.title, course.description or "", course.department or ""] if part).strip()
        if not text:
            course.embedding = [0.0] * 1024
            continue
        course.embedding = service.embed_query(text)

    await db.commit()
    return len(rows)


async def import_course_dataset_csv(db: AsyncSession, csv_path: str | Path | None = None) -> int:
    dataset_path = Path(csv_path) if csv_path else DATASET_DIR / "sih_total_karmayogi_dataset_updated.csv.xls"
    rows = load_course_rows_from_csv(dataset_path)
    if not rows:
        return 0

    imported = 0
    for item in rows:
        existing = await db.scalar(select(Course).where(Course.external_id == item["external_id"]))
        if existing is None:
            course = Course(
                external_id=item["external_id"],
                title=item["title"],
                description=item["description"],
                provider=CourseProvider(item.get("provider", "igot")),
                course_type=CourseType(item.get("course_type", "course")),
                level=CourseLevel(item.get("level", "beginner")),
                duration_hours=item.get("duration_hours"),
                language=item.get("language", "English"),
                department=item.get("department") or item.get("domain"),
                url=item.get("url") or item.get("course_url"),
                thumbnail_url=item.get("thumbnail_url"),
            )
            db.add(course)
            imported += 1
        else:
            existing.title = item["title"]
            existing.description = item["description"]
            existing.department = item.get("department") or item.get("domain")
            existing.url = item.get("url") or item.get("course_url")
            existing.provider = CourseProvider(item.get("provider", "igot"))
            existing.course_type = CourseType(item.get("course_type", "course"))
            existing.level = CourseLevel(item.get("level", "beginner"))
            existing.language = item.get("language", "English")
            if existing.embedding is None:
                existing.embedding = EmbeddingService().embed_query(
                    " ".join(part for part in [existing.title, existing.description or "", existing.department or ""] if part).strip()
                )

    await db.commit()
    await sync_course_embeddings(db)
    return imported


async def seed_course_catalogue(db: AsyncSession) -> None:
    existing = await db.scalar(select(Course).limit(1))
    if existing:
        await sync_course_embeddings(db)
        return

    comps = (await db.execute(select(Competency))).scalars().all()
    by_name = {c.name.lower(): c for c in comps}

    dataset_candidates = [
        DATASET_DIR / "sih_total_karmayogi_dataset_updated.csv.xls",
        DATA / "courses.json",
    ]
    rows: list[dict] = []
    for candidate in dataset_candidates:
        if candidate.suffix.lower() == ".json":
            if candidate.exists():
                rows = json.loads(candidate.read_text(encoding="utf-8"))
                break
        elif candidate.exists():
            rows = load_course_rows_from_csv(candidate)
            if rows:
                break

    if not rows:
        rows = json.loads((DATA / "courses.json").read_text(encoding="utf-8"))

    for item in rows:
        if isinstance(item, dict) and "title" in item and "external_id" in item:
            course = Course(
                external_id=item.get("external_id"),
                title=item["title"],
                description=item.get("description"),
                provider=CourseProvider(item.get("provider", "igot")),
                course_type=CourseType(item.get("course_type", "course")),
                level=CourseLevel(item.get("level", "beginner")),
                duration_hours=item.get("duration_hours"),
                language=item.get("language", "English"),
                department=item.get("department") or item.get("domain"),
                url=item.get("url") or item.get("course_url"),
                thumbnail_url=item.get("thumbnail_url"),
            )
        else:
            course = Course(
                external_id=item.get("external_id"),
                title=item["title"],
                description=item.get("description") or item.get("summary"),
                provider=CourseProvider(item.get("provider", "igot")),
                course_type=CourseType(item.get("course_type", "course")),
                level=CourseLevel(item.get("level", "beginner")),
                duration_hours=item.get("duration_hours"),
                language=item.get("language", "English"),
                department=item.get("department") or item.get("domain"),
                url=item.get("url") or item.get("course_url"),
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
    await sync_course_embeddings(db)
