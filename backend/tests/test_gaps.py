from app.schemas.competency import SkillGapItem
from app.services.competency_service import compute_gap, gap_priority, overall_competency


def test_gap_calculation_example():
    python = compute_gap(2, 4)
    sql = compute_gap(3, 4)
    stats = compute_gap(4, 4)
    aiml = compute_gap(1, 3)
    assert python == 2
    assert sql == 1
    assert stats == 0
    assert aiml == 2
    assert gap_priority(python) == "high"
    assert gap_priority(sql) == "medium"
    assert gap_priority(stats) == "none"


def test_overall_competency_score():
    items = [
        SkillGapItem(competency="Python", domain="Technical", current_level=2, target_level=4, gap=2, priority="high"),
        SkillGapItem(competency="SQL", domain="Technical", current_level=3, target_level=4, gap=1, priority="medium"),
        SkillGapItem(competency="Sampling", domain="Statistical", current_level=4, target_level=4, gap=0, priority="none"),
        SkillGapItem(competency="AI/ML", domain="Technical", current_level=1, target_level=3, gap=2, priority="high"),
    ]
    score = overall_competency(items)
    assert 0 <= score <= 100
    assert score == round(100 * ((2 / 4) + (3 / 4) + (4 / 4) + (1 / 3)) / 4)
