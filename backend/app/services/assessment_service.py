from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.assessment import Assessment, AssessmentAttempt
from app.models.document import Document, DocumentChunk
from app.models.user import User
from app.services.embedding_service import chat_json
from app.services.rag_service import generate_mcqs_from_chunks, retrieve


async def generate_assessment(
    db: AsyncSession, user: User, document_id: str, num_questions: int, title: str | None
) -> Assessment:
    doc = await db.scalar(select(Document).where(Document.id == document_id, Document.user_id == user.id))
    if not doc:
        raise ValueError("Document not found")
    chunks = (
        await db.execute(select(DocumentChunk).where(DocumentChunk.document_id == document_id))
    ).scalars().all()
    texts = [c.content for c in chunks]
    if not texts:
        hits = await retrieve(db, "key concepts definitions methods", document_id, user.id, top_k=8)
        texts = [ch.content for _, ch in hits]
    questions = await generate_mcqs_from_chunks(texts, num_questions)
    assessment = Assessment(
        user_id=user.id,
        document_id=document_id,
        title=title or f"Quiz: {doc.filename}",
        questions=questions,
    )
    db.add(assessment)
    await db.commit()
    await db.refresh(assessment)
    return assessment


def public_questions(assessment: Assessment) -> list[dict]:
    return [
        {"question": q["question"], "options": q["options"], "explanation": None}
        for q in (assessment.questions or [])
    ]


async def submit_assessment(db: AsyncSession, user: User, assessment: Assessment, answers: list[int]) -> AssessmentAttempt:
    questions = assessment.questions or []
    details = []
    correct = 0
    for i, q in enumerate(questions):
        expected = int(q.get("correct_answer", 0))
        given = answers[i] if i < len(answers) else -1
        ok = given == expected
        if ok:
            correct += 1
        details.append(
            {
                "index": i,
                "question": q.get("question"),
                "submitted": given,
                "correct_answer": expected,
                "is_correct": ok,
                "explanation": q.get("explanation", ""),
            }
        )
    total = max(len(questions), 1)
    incorrect = total - correct
    percentage = round(100.0 * correct / total, 2)
    fb = await chat_json(
        "Give short personalized quiz feedback for a government statistical officer. Do not invent facts.",
        f"Score {correct}/{total} ({percentage}%). Wrong items: {[d for d in details if not d['is_correct']][:5]}",
    )
    if not fb.strip():
        if percentage >= 80:
            fb = "Strong grasp of the uploaded material. Review missed items and apply the methods in your current assignment."
        elif percentage >= 50:
            fb = "Partial understanding. Re-read the sections behind the incorrect answers and retry the quiz."
        else:
            fb = "The uploaded material needs another pass. Focus on definitions and worked examples before reassessing."
    attempt = AssessmentAttempt(
        assessment_id=assessment.id,
        user_id=user.id,
        answers=answers,
        score=float(correct),
        correct=correct,
        incorrect=incorrect,
        percentage=percentage,
        feedback=fb.strip(),
    )
    db.add(attempt)
    await db.commit()
    await db.refresh(attempt)
    attempt._details = details  # type: ignore[attr-defined]
    return attempt
