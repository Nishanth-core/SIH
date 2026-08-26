from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.course import Course
from app.services.embedding_service import EmbeddingService


async def search_courses(db: AsyncSession, query: str, limit: int = 10):
    embedding = EmbeddingService().embed_query(query)
    distance = Course.embedding.cosine_distance(embedding)

    result = await db.execute(
        select(Course, distance.label("distance"))
        .where(Course.embedding.is_not(None), Course.is_active.is_(True))
        .order_by(distance)
        .limit(limit)
    )
    return result.all()
