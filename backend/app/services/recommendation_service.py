from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.course import Course, CourseCompetency
from app.models.user import User
from app.schemas.course import CoursePublic, RecommendationItem
from app.services.competency_service import get_gaps
from app.services.embedding_service import cosine, embed_texts


def _course_public(course: Course) -> CoursePublic:
    names = [cc.competency.name for cc in course.competencies if cc.competency]
    return CoursePublic(
        id=course.id,
        external_id=course.external_id,
        title=course.title,
        description=course.description,
        provider=course.provider,
        url=course.url,
        difficulty=course.difficulty,
        duration_hours=course.duration_hours,
        category=course.category,
        tags=list(course.tags or []),
        competencies=names,
    )


async def list_courses(db: AsyncSession) -> list[CoursePublic]:
    courses = (
        await db.execute(
            select(Course).options(selectinload(Course.competencies).selectinload(CourseCompetency.competency))
        )
    ).scalars().unique().all()
    return [_course_public(c) for c in courses]


async def recommend_courses(db: AsyncSession, user: User, limit: int = 8) -> list[RecommendationItem]:
    gaps = await get_gaps(db, user)
    gap_map = {g.competency: g for g in gaps.skill_gaps if g.gap > 0}
    courses = (
        await db.execute(
            select(Course).options(selectinload(Course.competencies).selectinload(CourseCompetency.competency))
        )
    ).scalars().unique().all()

    query_parts = [f"Need training in {g.competency} (gap {g.gap})" for g in gaps.skill_gaps if g.gap > 0]
    query = "; ".join(query_parts) or "official statistics capacity building"
    q_vec = (await embed_texts([query], input_type="search_query"))[0]

    ranked: list[RecommendationItem] = []
    for course in courses:
        names = [cc.competency.name for cc in course.competencies if cc.competency]
        matched = [n for n in names if n in gap_map]
        gap_score = sum(gap_map[n].gap for n in matched)
        sem = cosine(q_vec, course.embedding) if course.embedding else 0.0
        if gap_score == 0 and sem < 0.15:
            continue
        score = gap_score * 2.0 + sem
        why = (
            f"Recommended from the verified catalogue because it addresses: {', '.join(matched)}."
            if matched
            else f"Semantically related to your competency gaps in official statistics."
        )
        ranked.append(
            RecommendationItem(
                course=_course_public(course),
                score=round(score, 4),
                reason=why,
                matched_gaps=matched,
            )
        )
    ranked.sort(key=lambda r: r.score, reverse=True)
    return ranked[:limit]
