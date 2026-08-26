from types import SimpleNamespace

from app.services.recommendation_service import validate_ranked_candidates


def test_validate_ranked_candidates_rejects_unknown_course_ids():
    existing = [
        SimpleNamespace(external_id="101", id="c1"),
        SimpleNamespace(external_id="102", id="c2"),
    ]

    ranked = [
        {"course_id": "101", "priority": 1, "reason": "Covers the sampling gap."},
        {"course_id": "9999", "priority": 2, "reason": "This course does not exist."},
    ]

    cleaned = validate_ranked_candidates(ranked, existing)

    assert [item["course_id"] for item in cleaned] == ["101"]
