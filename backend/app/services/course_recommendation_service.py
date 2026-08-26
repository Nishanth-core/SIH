from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.competency import UserCompetency
from app.models.user import User
from app.services.competency_service import get_gaps
from app.services.course_search_service import search_courses
from app.services.course_selector_service import CourseSelectorService
from app.services.course_selector_validation import validate_course_selection


async def build_user_recommendation_profile(db: AsyncSession, user: User) -> dict:
    gaps = await get_gaps(db, user)
    rows = (
        await db.execute(
            select(UserCompetency)
            .where(UserCompetency.user_id == user.id)
            .order_by(UserCompetency.current_level.desc())
        )
    ).scalars().all()

    skills = [
        item.competency.name for item in rows if item.competency and item.current_level > 0
    ]
    skill_gaps = [item.competency for item in gaps.skill_gaps if item.gap > 0]

    return {
        "job_role": gaps.job_role or user.designation or "Statistical Officer",
        "experience_years": user.experience_years or 0,
        "skills": skills,
        "skill_gaps": skill_gaps,
        "learning_objectives": skill_gaps,
    }


async def recommend_courses(
    db: AsyncSession,
    user_profile: dict,
    limit_candidates: int = 15,
    max_recommendations: int = 5,
):
    search_query = f"""
Role:
{user_profile.get('job_role', '')}

Experience:
{user_profile.get('experience_years', '')}

Current competencies:
{', '.join(user_profile.get('skills', []))}

Competency gaps:
{', '.join(user_profile.get('skill_gaps', []))}

Learning objectives:
{', '.join(user_profile.get('learning_objectives', []))}
""".strip()

    search_results = await search_courses(db=db, query=search_query, limit=limit_candidates)
    candidates = []
    for course, distance in search_results:
        candidates.append(
            {
                "course_id": str(course.external_id or course.id),
                "title": course.title,
                "description": course.description or "",
                "domain": course.department or "General",
                "course_url": course.url or "",
                "similarity": round(1 - float(distance), 4),
            }
        )

    if not candidates:
        return []

    selector = CourseSelectorService()
    result = selector.select_courses(
        user_profile=user_profile,
        candidates=candidates,
        max_recommendations=max_recommendations,
    )
    recommendations = validate_course_selection(
        result=result,
        candidates=candidates,
        max_recommendations=max_recommendations,
    )

    candidate_map = {str(course["course_id"]): course for course in candidates}
    final_results = []
    for recommendation in recommendations:
        course_id = str(recommendation["course_id"])
        course = candidate_map[course_id]
        final_results.append(
            {
                "course_id": course["course_id"],
                "title": course["title"],
                "description": course["description"],
                "domain": course["domain"],
                "course_url": course["course_url"],
                "priority": recommendation["priority"],
                "relevance_score": recommendation["relevance_score"],
                "semantic_similarity": course["similarity"],
                "reason": recommendation["reason"],
            }
        )

    return final_results
