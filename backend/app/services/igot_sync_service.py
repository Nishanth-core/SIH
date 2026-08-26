from datetime import datetime, timezone

from sqlalchemy import select

from app.core.database import AsyncSession
from app.models.competency import Competency
from app.models.course import Course
from app.models.course_competency import CourseCompetency
from app.models.igot_sync import IGOTSyncLog
from app.services.course_embedding_service import generate_course_embedding
from app.services.igot_factory import get_igot_client
from app.services.igot_mapper import normalize_igot_course


async def map_course_competencies(db: AsyncSession, course: Course, competency_names: list[str]):
    for competency_name in competency_names:
        result = await db.execute(select(Competency).where(Competency.name.ilike(competency_name)))
        competency = result.scalars().first()
        if not competency:
            continue

        existing = await db.execute(
            select(CourseCompetency).where(
                CourseCompetency.course_id == course.id,
                CourseCompetency.competency_id == competency.id,
            )
        )
        if existing.scalars().first():
            continue

        db.add(
            CourseCompetency(
                course_id=course.id,
                competency_id=competency.id,
                target_level=3,
                relevance_score=1.0,
            )
        )


async def sync_igot_courses(db: AsyncSession):
    sync_log = IGOTSyncLog(status="running")
    db.add(sync_log)
    await db.commit()

    try:
        client = get_igot_client()
        data = await client.get_courses()
        courses = data.get("courses", data)

        created = 0
        updated = 0
        competencies_mapped = 0
        embeddings_generated = 0

        for raw_course in courses:
            normalized = normalize_igot_course(raw_course)
            result = await db.execute(select(Course).where(Course.external_id == normalized.external_id))
            existing = result.scalars().first()

            if existing:
                existing.title = normalized.title
                existing.description = normalized.description
                existing.provider = normalized.provider
                existing.language = normalized.language
                existing.url = normalized.url
                existing.duration_hours = normalized.duration_hours
                course = existing
                updated += 1
            else:
                course = Course(
                    external_id=normalized.external_id,
                    title=normalized.title,
                    description=normalized.description,
                    provider=normalized.provider,
                    language=normalized.language,
                    url=normalized.url,
                    duration_hours=normalized.duration_hours,
                    is_active=True,
                )
                db.add(course)
                await db.flush()
                created += 1

            await map_course_competencies(db, course, normalized.competencies)
            course.embedding = await generate_course_embedding(course)
            embeddings_generated += 1

            competencies_mapped += len(normalized.competencies)

        sync_log.status = "completed"
        sync_log.courses_processed = len(courses)
        sync_log.courses_created = created
        sync_log.courses_updated = updated
        sync_log.completed_at = datetime.now(timezone.utc)
        await db.commit()

        return {
            "status": "completed",
            "mode": "mock" if "Mock" in type(client).__name__ else "real",
            "processed": len(courses),
            "created": created,
            "updated": updated,
            "competencies_mapped": competencies_mapped,
            "embeddings_generated": embeddings_generated,
        }
    except Exception as exc:
        await db.rollback()
        sync_log.status = "failed"
        sync_log.error_message = str(exc)
        sync_log.completed_at = datetime.now(timezone.utc)
        db.add(sync_log)
        await db.commit()
        raise
