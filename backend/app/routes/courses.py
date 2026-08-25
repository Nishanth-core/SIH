import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.competency import Competency
from app.models.course import Course, CourseLevel, CourseProvider
from app.models.course_competency import CourseCompetency
from app.models.user import User
from app.schemas.course import CourseCompetencyCreate, CourseCompetencyOut, CourseResponse

router = APIRouter(prefix="/courses", tags=["Courses"])


def to_course_response(course: Course) -> CourseResponse:
    mappings = []
    for item in course.competencies or []:
        mappings.append(
            CourseCompetencyOut(
                competency_id=item.competency_id,
                competency=item.competency.name if item.competency else "",
                domain=item.competency.domain if item.competency else "",
                target_level=item.target_level,
                relevance_score=item.relevance_score,
            )
        )
    return CourseResponse(
        id=course.id,
        external_id=course.external_id,
        title=course.title,
        description=course.description,
        provider=course.provider,
        course_type=course.course_type,
        level=course.level,
        duration_hours=course.duration_hours,
        language=course.language,
        department=course.department,
        url=course.url,
        thumbnail_url=course.thumbnail_url,
        is_active=course.is_active,
        competencies=mappings,
    )


def _course_query():
    return select(Course).options(
        selectinload(Course.competencies).selectinload(CourseCompetency.competency)
    )


@router.get("", response_model=list[CourseResponse])
async def list_courses(
    provider: str | None = None,
    level: str | None = None,
    search: str | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
):
    query = _course_query().where(Course.is_active.is_(True))
    if provider:
        try:
            query = query.where(Course.provider == CourseProvider(provider))
        except ValueError:
            return []
    if level:
        try:
            query = query.where(Course.level == CourseLevel(level))
        except ValueError:
            return []
    if search:
        query = query.where(Course.title.ilike(f"%{search}%"))
    rows = (await db.execute(query.order_by(Course.title))).scalars().unique().all()
    return [to_course_response(course) for course in rows]


@router.get("/{course_id}", response_model=CourseResponse)
async def get_course(course_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    course = (
        await db.execute(_course_query().where(Course.id == course_id, Course.is_active.is_(True)))
    ).scalars().unique().one_or_none()
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")
    return to_course_response(course)


@router.post("/{course_id}/competencies")
async def add_course_competency(
    course_id: uuid.UUID,
    payload: CourseCompetencyCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    course = await db.scalar(select(Course).where(Course.id == course_id))
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")
    competency = await db.scalar(select(Competency).where(Competency.id == payload.competency_id))
    if competency is None:
        raise HTTPException(status_code=404, detail="Competency not found")
    duplicate = await db.scalar(
        select(CourseCompetency).where(
            CourseCompetency.course_id == course_id,
            CourseCompetency.competency_id == payload.competency_id,
        )
    )
    if duplicate:
        raise HTTPException(status_code=409, detail="Competency already mapped to this course")
    mapping = CourseCompetency(
        course_id=course_id,
        competency_id=payload.competency_id,
        target_level=payload.target_level,
        relevance_score=payload.relevance_score,
    )
    db.add(mapping)
    await db.commit()
    await db.refresh(mapping)
    return {"message": "Course competency mapping created", "id": mapping.id}
