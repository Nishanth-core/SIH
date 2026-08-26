from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.course import Course


async def semantic_course_search(db: AsyncSession, query_embedding: list[float], limit: int = 10):
    distance = Course.embedding.cosine_distance(query_embedding)
    result = await db.execute(
        select(Course, distance.label("distance"))
        .where(Course.is_active.is_(True), Course.embedding.is_not(None))
        .order_by(distance)
        .limit(limit)
    )
    return result.all()


def build_gap_query(role_name: str, competency_name: str, current_level: int, required_level: int) -> str:
    gap = required_level - current_level
    return (
        f"Job role: {role_name}\n\n"
        f"Competency: {competency_name}\n\n"
        f"Current competency level: {current_level}/5\n\n"
        f"Required competency level: {required_level}/5\n\n"
        f"Skill gap: {gap}\n\n"
        f"Learning objective: Improve {competency_name} to meet the requirements of the {role_name} role."
    ).strip()
