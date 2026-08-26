from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.competency import Competency
from app.models.course import Course
from app.models.recommendation import CourseRecommendation
from app.models.user import User
from app.schemas.course import CoursePublic, RecommendationItem
from app.schemas.recommendation import GroundedRecommendationPayload, RecommendationResponse
from app.services.competency_service import get_gaps
from app.services.course_recommendation_service import build_user_recommendation_profile, recommend_courses
from app.services.recommendation_service import (
    generate_recommendations_for_user,
    list_courses,
    recommend_courses as legacy_recommend_courses,
)

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.get("", response_model=list[RecommendationItem])
async def recommendations(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await legacy_recommend_courses(db, user)


@router.get("/me/grounded", response_model=GroundedRecommendationPayload)
async def grounded_recommendations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    profile = await build_user_recommendation_profile(db, current_user)
    gap_payload = await get_gaps(db, current_user)
    raw_recommendations = await recommend_courses(
        db=db,
        user_profile=profile,
        limit_candidates=15,
        max_recommendations=5,
    )

    skill_gaps = []
    for item in gap_payload.skill_gaps:
        if item.gap <= 0:
            continue
        score = max(0, min(100, int(round((item.current_level / max(item.target_level, 1)) * 100))))
        skill_gaps.append({"skill": item.competency, "score": score})

    return {
        "learner": {
            "job_role": profile["job_role"],
            "competency_score": gap_payload.overall_competency,
        },
        "skill_gaps": skill_gaps,
        "recommendations": [
            {
                "course_id": str(item["course_id"]),
                "title": item["title"],
                "domain": item["domain"],
                "priority": int(item["priority"]),
                "relevance_score": float(item["relevance_score"]),
                "reason": item["reason"],
                "course_url": item.get("course_url"),
            }
            for item in raw_recommendations
        ],
    }


@router.post("/courses", response_model=GroundedRecommendationPayload)
async def generate_grounded_recommendations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await grounded_recommendations(current_user=current_user, db=db)


@router.get("/me", response_model=list[RecommendationResponse])
async def get_my_recommendations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    rows = (
        await db.execute(
            select(CourseRecommendation, Course, Competency)
            .join(Course, Course.id == CourseRecommendation.course_id)
            .outerjoin(Competency, Competency.id == CourseRecommendation.competency_id)
            .where(CourseRecommendation.user_id == current_user.id)
            .order_by(CourseRecommendation.match_score.desc())
        )
    ).all()

    return [
        RecommendationResponse(
            id=row.CourseRecommendation.id,
            course_id=row.Course.id,
            course_title=row.Course.title,
            competency_id=row.CourseRecommendation.competency_id,
            competency_name=row.Competency.name if row.Competency else None,
            match_score=row.CourseRecommendation.match_score,
            priority=row.CourseRecommendation.priority,
            reason=row.CourseRecommendation.reason,
        )
        for row in rows
    ]


@router.post("/generate")
async def generate_my_recommendations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    recommendations = await generate_recommendations_for_user(db, current_user)
    return {"message": "Recommendations generated", "count": len(recommendations)}


@router.get("/courses", response_model=list[CoursePublic])
async def courses(db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    return await list_courses(db)
