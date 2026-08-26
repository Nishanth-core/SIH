from uuid import uuid4

from app.schemas.assessment import GenerateQuizRequest
from app.services.quiz_generation_service import QuizGenerationService
from app.services.quiz_validation_service import validate_questions


def test_generate_quiz_request_accepts_document_and_source_metadata():
    payload = GenerateQuizRequest(
        document_id=str(uuid4()),
        question_count=2,
        difficulty="medium",
    )
    assert payload.document_id is not None
    assert payload.question_count == 2
    assert payload.difficulty == "medium"


def test_generated_questions_include_source_metadata():
    context = """
    Sampling is the process of selecting a subset of observations from a population.
    Simple random sampling gives every unit an equal chance of selection.
    Stratified sampling divides a population into groups called strata before sampling.
    """

    questions = QuizGenerationService().generate_mcqs(context=context, question_count=2, difficulty="medium")

    validate_questions(questions, 2)
    assert all("source_chunk_index" in q for q in questions)
    assert all(isinstance(q["source_chunk_index"], int) for q in questions)
