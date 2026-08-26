import asyncio

from app.schemas.assessment import AssessmentResult
from app.services.assessment_competency_service import score_to_level
from app.services.quiz_generation_service import QuizGenerationService
from app.services.quiz_validation_service import validate_questions
from app.services.rag_service import generate_mcqs_from_chunks


def test_assessment_result_accepts_gap_and_recommendation_payloads():
    payload = AssessmentResult(
        assessment_id="11111111-1111-1111-1111-111111111111",
        score=8.0,
        correct=8,
        incorrect=2,
        percentage=80.0,
        feedback="Good work",
        details=[],
        competency_updates=[{"competency": "Python", "score_percentage": 80.0, "current_level": 4, "target_level": 4, "gap": 0}],
        skill_gaps=[{"competency": "SQL", "domain": "Technical", "current_level": 2, "target_level": 4, "gap": 2, "priority": "high"}],
        recommended_courses=[{"course": {"id": "22222222-2222-2222-2222-222222222222", "title": "Advanced SQL", "provider": "NITI Aayog", "difficulty": "intermediate", "category": "Technical", "competencies": ["SQL"]}, "match_score": 87.5, "reason": "Targets SQL gap", "competency_gap": 2.0, "priority": "high", "matched_gaps": ["SQL"]}],
    )

    assert payload.competency_updates[0].competency == "Python"
    assert payload.skill_gaps[0].competency == "SQL"
    assert payload.recommended_courses[0].match_score == 87.5


def test_generated_questions_include_competency_metadata():
    context = """
    Sampling is the process of selecting a subset of units from a population.
    Stratified sampling divides a population into groups called strata before sampling.
    Data analysis helps turn raw data into evidence-based decisions.
    """

    questions = QuizGenerationService().generate_mcqs(
        context=context,
        question_count=2,
        difficulty="medium",
    )

    validate_questions(questions, 2)
    assert all(isinstance(q.get("competency"), str) and q["competency"].strip() for q in questions)


def test_generated_assessment_questions_use_canonical_competency_names():
    questions = asyncio.run(
        generate_mcqs_from_chunks(
            [
                "Sampling is the process of selecting a subset of units from a population.",
                "Data analysis supports evidence-based decision making for public policy.",
            ],
            2,
        )
    )

    valid_names = {
        "Sampling",
        "Survey Design",
        "Statistics",
        "Data Quality Frameworks",
        "Data Visualization",
        "Python",
        "SQL",
        "AI/ML",
        "Decision Making",
        "Ethics",
    }
    assert questions
    assert all(q.get("competency") in valid_names for q in questions)


def test_score_to_level_thresholds():
    assert score_to_level(10) == 0
    assert score_to_level(35) == 1
    assert score_to_level(55) == 2
    assert score_to_level(70) == 3
    assert score_to_level(82) == 4
    assert score_to_level(95) == 5
