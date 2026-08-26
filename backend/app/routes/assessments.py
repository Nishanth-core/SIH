from pathlib import Path
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.assessment import Assessment, QuizQuestion
from app.models.document import Document
from app.models.user import User
from app.schemas.assessment import (
    AssessmentPublic,
    AssessmentResult,
    GenerateAssessmentRequest,
    GenerateQuizRequest,
    MaterialProcessResponse,
    MaterialUploadResponse,
    QuestionPublic,
    QuizQuestionResponse,
    QuizResponse,
    SubmitAssessmentRequest,
)
from app.models.assessment import Quiz
from app.services.assessment_service import (
    generate_assessment,
    generate_document_quiz,
    public_questions,
    submit_assessment,
)
from app.services.material_processing_service import process_material

router = APIRouter(prefix="/assessments", tags=["assessments"])
ALLOWED_EXTENSIONS = {"pdf", "docx", "pptx", "txt"}
MAX_FILE_SIZE = 20 * 1024 * 1024


@router.post("/materials/upload", response_model=MaterialUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_material(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    filename = file.filename or ""
    extension = Path(filename).suffix.lower().lstrip(".")
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Unsupported file type. Allowed: PDF, DOCX, PPTX, TXT")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File exceeds 20 MB limit")

    upload_root = Path(settings.UPLOAD_DIR)
    upload_root.mkdir(parents=True, exist_ok=True)

    document = Document(
        user_id=user.id,
        filename=filename,
        file_type=extension,
        storage_path="",
    )
    db.add(document)
    await db.flush()

    dest = upload_root / f"{document.id}_{filename}"
    dest.write_bytes(content)
    document.storage_path = str(dest)
    await db.commit()
    await db.refresh(document)

    return MaterialUploadResponse(
        id=document.id,
        filename=document.filename,
        file_type=document.file_type,
        status="uploaded",
    )


@router.post("/materials/{material_id}/process", response_model=MaterialProcessResponse)
async def process_material_endpoint(
    material_id: UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    material = await db.scalar(
        select(Document).where(
            Document.id == material_id,
            Document.user_id == user.id,
        )
    )
    if not material:
        raise HTTPException(status_code=404, detail="Document not found")

    try:
        chunk_count = await process_material(db, material)
    except Exception as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return MaterialProcessResponse(
        material_id=material.id,
        status="processed",
        chunks_created=chunk_count,
    )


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


@router.post("/quizzes/generate", response_model=QuizResponse)
@router.post("/generate-quiz", response_model=QuizResponse)
async def generate_quiz(
    payload: GenerateQuizRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        quiz = await generate_document_quiz(
            db=db,
            user=user,
            document_id=payload.document_id,
            question_count=payload.question_count,
            difficulty=payload.difficulty,
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    rows = (
        await db.execute(
            select(QuizQuestion)
            .where(QuizQuestion.quiz_id == quiz.id)
            .order_by(QuizQuestion.order_index)
        )
    ).scalars().all()

    questions = []
    for q in rows:
        questions.append(
            QuizQuestionResponse(
                id=q.id,
                question_text=q.question,
                options=q.options,
            )
        )

    return QuizResponse(
        id=quiz.id,
        title=quiz.title,
        difficulty=quiz.difficulty,
        question_count=quiz.question_count,
        questions=questions,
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
