from app.schemas.course import CoursePublic, RecommendationItem


def test_recommendation_schema_fields():
    item = RecommendationItem(
        course=CoursePublic(
            id="00000000-0000-0000-0000-000000000001",
            title="Python for Data Analysis",
            description="Python analytics", 
            provider="igot",
            url="https://example.com",
            difficulty="intermediate",
            duration_hours=15,
            category="Technical",
            tags=["python", "analytics"],
            competencies=["Python", "Data Visualization"],
        ),
        match_score=91.4,
        reason="Your current Python competency is below the level required for your role.",
        competency_gap=2.1,
        priority="high",
    )

    assert item.match_score == 91.4
    assert item.priority == "high"
    assert item.course.title == "Python for Data Analysis"
    assert item.course.competencies[0] == "Python"
