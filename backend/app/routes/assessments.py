from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.assessment import Assessment
from app.models.user import User
from app.schemas.assessment import (
    AssessmentPublic,
    AssessmentResult,
    GenerateAssessmentRequest,
    QuestionPublic,
    SubmitAssessmentRequest,
)
from app.services.assessment_service import generate_assessment, public_questions, submit_assessment

router = APIRouter(prefix="/assessments", tags=["assessments"])


@router.post("/generate", response_model=AssessmentPublic)
async def generate(
    payload: GenerateAssessmentRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        assessment = await generate_assessment(db, user, payload.document_id, payload.num_questions, payload.title)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    return AssessmentPublic(
        id=assessment.id,
        title=assessment.title,
        document_id=assessment.document_id,
        questions=[QuestionPublic(**q) for q in public_questions(assessment)],
    )


@router.get("/{assessment_id}", response_model=AssessmentPublic)
async def get_assessment(
    assessment_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    assessment = await db.scalar(
        select(Assessment).where(Assessment.id == assessment_id, Assessment.user_id == user.id)
    )
    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")
    return AssessmentPublic(
        id=assessment.id,
        title=assessment.title,
        document_id=assessment.document_id,
        questions=[QuestionPublic(**q) for q in public_questions(assessment)],
    )


@router.post("/{assessment_id}/submit", response_model=AssessmentResult)
async def submit(
    assessment_id: str,
    payload: SubmitAssessmentRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    assessment = await db.scalar(
        select(Assessment).where(Assessment.id == assessment_id, Assessment.user_id == user.id)
    )
    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")
    attempt = await submit_assessment(db, user, assessment, payload.answers)
    details = getattr(attempt, "_details", [])
    return AssessmentResult(
        assessment_id=assessment.id,
        score=attempt.score,
        correct=attempt.correct,
        incorrect=attempt.incorrect,
        percentage=attempt.percentage,
        feedback=attempt.feedback or "",
        details=details,
        competency_updates=getattr(attempt, "_competency_updates", []),
        skill_gaps=getattr(attempt, "_skill_gaps", []),
        recommended_courses=getattr(attempt, "_recommended_courses", []),
    )


@router.get("/{assessment_id}/result", response_model=AssessmentResult)
async def result(
    assessment_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from sqlalchemy.orm import selectinload

    assessment = await db.scalar(
        select(Assessment)
        .options(selectinload(Assessment.attempts))
        .where(Assessment.id == assessment_id, Assessment.user_id == user.id)
    )
    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")
    attempts = list(assessment.attempts or [])
    if not attempts:
        raise HTTPException(status_code=404, detail="No submission yet")
    attempt = attempts[-1]
    details = []
    for i, q in enumerate(assessment.questions or []):
        given = attempt.answers[i] if i < len(attempt.answers) else -1
        expected = int(q.get("correct_answer", 0))
        details.append(
            {
                "index": i,
                "question": q.get("question"),
                "submitted": given,
                "correct_answer": expected,
                "is_correct": given == expected,
                "explanation": q.get("explanation", ""),
            }
        )
    return AssessmentResult(
        assessment_id=assessment.id,
        score=attempt.score,
        correct=attempt.correct,
        incorrect=attempt.incorrect,
        percentage=attempt.percentage,
        feedback=attempt.feedback or "",
        details=details,
        competency_updates=getattr(attempt, "_competency_updates", []),
        skill_gaps=getattr(attempt, "_skill_gaps", []),
        recommended_courses=getattr(attempt, "_recommended_courses", []),
    )
