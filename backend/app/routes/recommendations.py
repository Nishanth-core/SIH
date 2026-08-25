from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.course import CoursePublic, RecommendationItem
from app.services.recommendation_service import list_courses, recommend_courses

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.get("", response_model=list[RecommendationItem])
async def recommendations(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await recommend_courses(db, user)


@router.get("/courses", response_model=list[CoursePublic])
async def courses(db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    return await list_courses(db)
