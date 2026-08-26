from app.services.recommendation_service import (
    calculate_match_score,
    calculate_priority,
    build_reason,
)


def test_calculate_match_score_rule_based():
    score = calculate_match_score(
        current_level=2,
        required_level=4,
        target_level=4,
        relevance_score=1.0,
    )
    assert score == 72.0


def test_priority_and_reason_are_explainable():
    assert calculate_priority(2, 4) == "high"
    reason = build_reason("Python", 2, 4, 4)
    assert "Python" in reason
    assert "level 2" in reason
    assert "requires level 4" in reason
