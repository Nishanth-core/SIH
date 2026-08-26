from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.assessment import Assessment, AssessmentAttempt, Quiz, QuizQuestion
from app.models.competency import Competency
from app.models.document import Document, DocumentChunk
from app.models.user import User
from app.services.competency_service import get_gaps, update_competencies_from_assessment
from app.services.document_embedding_service import generate_query_embedding
from app.services.document_search_service import search_document_chunks
from app.services.embedding_service import chat_json
from app.services.quiz_generation_service import QuizGenerationService
from app.services.quiz_validation_service import validate_questions
from app.services.rag_service import generate_mcqs_from_chunks, retrieve
from app.services.recommendation_service import recommend_courses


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
    competency_rows = (await db.execute(select(Competency))).scalars().all()
    canonical_competencies = [row.name for row in competency_rows]
    questions = await generate_mcqs_from_chunks(texts, num_questions, canonical_competencies)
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


async def generate_document_quiz(
    db: AsyncSession,
    user: User,
    document_id: str,
    question_count: int,
    difficulty: str,
    title: str | None = None,
) -> Quiz:
    doc = await db.scalar(select(Document).where(Document.id == document_id, Document.user_id == user.id))
    if not doc:
        raise ValueError("Document not found")

    chunks = (
        await db.execute(select(DocumentChunk).where(DocumentChunk.document_id == document_id, DocumentChunk.embedding.is_not(None)))
    ).scalars().all()
    if not chunks:
        raise ValueError("Document has no indexed chunks for quiz generation")

    query = (doc.filename or "core concepts").rsplit(".", 1)[0].replace("_", " ")
    query_embedding = await generate_query_embedding(query)
    if not query_embedding:
        query_embedding = [0.0] * 1024
    ranked = await search_document_chunks(db, document_id, query_embedding, limit=max(5, question_count * 2))
    ranked_chunks = [chunk for _, chunk in ranked] if ranked else chunks
    context_sections = []
    for idx, chunk in enumerate(ranked_chunks[:max(5, question_count * 2)]):
        context_sections.append(f"SOURCE CHUNK {idx}:\n{chunk.content.strip()}")

    if not context_sections:
        context_sections = [f"SOURCE CHUNK 0:\n{chunk.content.strip()}" for chunk in chunks[:3]]

    service = QuizGenerationService()
    raw_questions = service.generate_mcqs(
        context="\n\n".join(context_sections),
        question_count=question_count,
        difficulty=difficulty,
    )
    validate_questions(raw_questions, question_count)

    quiz = Quiz(
        user_id=user.id,
        learning_material_id=None,
        title=title or f"Quiz: {doc.filename}",
        description=f"Generated from {doc.filename}",
        status="active",
        difficulty=difficulty,
        question_count=len(raw_questions),
    )
    db.add(quiz)
    await db.flush()

    for index, q in enumerate(raw_questions):
        raw_source_index = int(q.get("source_chunk_index", 0))
        chunk = ranked_chunks[raw_source_index] if raw_source_index < len(ranked_chunks) else ranked_chunks[0]
        question = QuizQuestion(
            quiz_id=quiz.id,
            question=str(q["question"]),
            options=list(q["options"]),
            correct_answer_index=int(q["correct_option"]),
            explanation=str(q.get("explanation") or ""),
            source_chunk_id=chunk.id,
            order_index=index,
        )
        db.add(question)

    await db.commit()
    await db.refresh(quiz)
    return quiz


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
    await db.flush()

    competency_updates = await update_competencies_from_assessment(
        db=db,
        user=user,
        questions=questions,
        answers=answers,
    )
    gaps = await get_gaps(db, user)
    recommendations = await recommend_courses(db, user, limit=8)

    await db.commit()
    await db.refresh(attempt)
    attempt._details = details  # type: ignore[attr-defined]
    attempt._competency_updates = competency_updates  # type: ignore[attr-defined]
    attempt._skill_gaps = gaps.skill_gaps  # type: ignore[attr-defined]
    attempt._recommended_courses = recommendations  # type: ignore[attr-defined]
    return attempt
