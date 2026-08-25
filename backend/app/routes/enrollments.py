import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.course import Course
from app.models.course_enrollment import CourseEnrollment, EnrollmentStatus
from app.models.user import User
from app.schemas.course import EnrollmentCreate, EnrollmentUpdate

router = APIRouter(prefix="/enrollments", tags=["Enrollments"])


@router.post("")
async def enroll(
    payload: EnrollmentCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    course = await db.scalar(
        select(Course).where(Course.id == payload.course_id, Course.is_active.is_(True))
    )
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")
    existing = await db.scalar(
        select(CourseEnrollment).where(
            CourseEnrollment.user_id == current_user.id,
            CourseEnrollment.course_id == payload.course_id,
        )
    )
    if existing:
        raise HTTPException(status_code=409, detail="Already enrolled in this course")
    enrollment = CourseEnrollment(
        user_id=current_user.id,
        course_id=payload.course_id,
        status=EnrollmentStatus.ENROLLED,
    )
    db.add(enrollment)
    await db.commit()
    await db.refresh(enrollment)
    return {
        "id": enrollment.id,
        "course_id": enrollment.course_id,
        "status": enrollment.status,
        "progress_percent": enrollment.progress_percent,
    }


@router.get("/me")
async def get_my_enrollments(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(CourseEnrollment, Course)
        .join(Course, Course.id == CourseEnrollment.course_id)
        .where(CourseEnrollment.user_id == current_user.id)
        .order_by(CourseEnrollment.enrolled_at.desc())
    )
    return [
        {
            "enrollment_id": enrollment.id,
            "course_id": course.id,
            "course_title": course.title,
            "provider": course.provider,
            "status": enrollment.status,
            "progress_percent": enrollment.progress_percent,
            "learning_hours": enrollment.learning_hours,
            "enrolled_at": enrollment.enrolled_at,
            "completed_at": enrollment.completed_at,
        }
        for enrollment, course in result.all()
    ]


@router.patch("/{enrollment_id}")
async def update_enrollment(
    enrollment_id: uuid.UUID,
    payload: EnrollmentUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    enrollment = await db.scalar(
        select(CourseEnrollment).where(
            CourseEnrollment.id == enrollment_id,
            CourseEnrollment.user_id == current_user.id,
        )
    )
    if enrollment is None:
        raise HTTPException(status_code=404, detail="Enrollment not found")
    if payload.progress_percent is not None:
        enrollment.progress_percent = payload.progress_percent
    if payload.learning_hours is not None:
        enrollment.learning_hours = payload.learning_hours
    if payload.status is not None:
        try:
            enrollment.status = EnrollmentStatus(payload.status)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid enrollment status")
        if enrollment.status == EnrollmentStatus.COMPLETED:
            enrollment.progress_percent = 100
            enrollment.completed_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(enrollment)
    return {
        "message": "Learning progress updated",
        "status": enrollment.status,
        "progress_percent": enrollment.progress_percent,
        "completed_at": enrollment.completed_at,
    }
