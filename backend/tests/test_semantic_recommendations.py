from app.services.embedding_service import calculate_final_score, distance_to_similarity
from app.services.recommendation_service import score_course_with_semantics


def test_calculate_final_score():
    score = calculate_final_score(rule_score=90, semantic_score=87)
    assert score == 88.8


def test_distance_to_similarity():
    sim = distance_to_similarity(0.1)
    assert sim == 90.0


def test_score_course_with_semantics_blends_scores():
    score = score_course_with_semantics(90, [1.0, 0.0], [1.0, 0.0])
    assert score == 94.0
