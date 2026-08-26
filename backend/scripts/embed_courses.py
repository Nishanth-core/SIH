import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlalchemy import select

from app.core.database import AsyncSessionLocal
from app.models.course import Course
from app.services.course_embedding_service import generate_course_embedding


async def embed_courses() -> None:
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(Course)
            .where(Course.embedding.is_(None), Course.is_active.is_(True))
            .order_by(Course.title)
        )
        courses = result.scalars().all()

        print(f"Found {len(courses)} courses")

        for course in courses:
            print(f"Embedding: {course.title}")
            course.embedding = await generate_course_embedding(course)

        await db.commit()
        print("Course embeddings generated successfully.")


if __name__ == "__main__":
    asyncio.run(embed_courses())
