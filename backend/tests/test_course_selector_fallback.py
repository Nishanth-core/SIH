from app.services.course_selector_service import CourseSelectorService
from app.services.learning_profile_service import build_learning_profile


class DummyGap:
    def __init__(self, competency, gap, current_level=1, target_level=4):
        self.competency = competency
        self.gap = gap
        self.current_level = current_level
        self.target_level = target_level


class DummyGapResponse:
    def __init__(self):
        self.job_role = "Statistical Officer"
        self.skill_gaps = [
            DummyGap("Sampling", 3),
            DummyGap("Data Quality", 2),
        ]
        self.profile = {"name": "Asha", "designation": "Statistical Officer"}


def test_build_learning_profile_extracts_skill_gaps():
    profile = build_learning_profile(DummyGapResponse())

    assert profile["job_role"] == "Statistical Officer"
    assert "Sampling" in profile["skill_gaps"]
    assert "Data Quality" in profile["skill_gaps"]


def test_course_selector_without_cohere_falls_back_to_database_candidates():
    service = CourseSelectorService(_api_key=None)
    candidates = [
        {"course_id": "101", "title": "Alpha", "domain": "Statistical", "description": "Sampling", "similarity": 0.90},
        {"course_id": "102", "title": "Beta", "domain": "Statistical", "description": "Data quality", "similarity": 0.80},
    ]

    result = service.select_courses({"skill_gaps": ["Sampling", "Data Quality"]}, candidates, max_recommendations=2)

    assert result["recommendations"][0]["course_id"] == "101"
    assert len(result["recommendations"]) == 2
