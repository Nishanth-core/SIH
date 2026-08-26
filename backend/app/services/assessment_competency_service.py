from collections import defaultdict

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.competency import Competency, UserCompetency
from app.models.user import User


def score_to_level(percentage: float) -> int:
    if percentage < 20:
        return 0
    if percentage < 40:
        return 1
    if percentage < 60:
        return 2
    if percentage < 75:
        return 3
    if percentage < 90:
        return 4
    return 5


async def update_competencies_from_assessment(
    db: AsyncSession,
    user: User,
    questions: list[dict],
    answers: list[int],
) -> dict:
    competency_results: dict[str, dict[str, int]] = defaultdict(
        lambda: {"correct": 0, "total": 0}
    )

    for index, question in enumerate(questions):
        competency_name = (question.get("competency") or "").strip()
        if not competency_name:
            continue

        expected = int(question.get("correct_answer", question.get("correct_option", 0)))
        given = answers[index] if index < len(answers) else -1

        competency_results[competency_name]["total"] += 1
        if given == expected:
            competency_results[competency_name]["correct"] += 1

    if not competency_results:
        return {}

    names = list(competency_results.keys())
    competence_rows = (await db.execute(select(Competency).where(Competency.name.in_(names)))).scalars().all()
    competency_by_name = {row.name.lower(): row for row in competence_rows}

    updated: dict[str, dict] = {}

    for name, stats in competency_results.items():
        total = stats["total"]
        correct = stats["correct"]
        if total == 0:
            continue

        percentage = round((correct / total) * 100, 2)
        assessed_level = score_to_level(percentage)

        competency = competency_by_name.get(name.lower())
        if competency is None:
            continue

        user_competency = await db.scalar(
            select(UserCompetency).where(
                UserCompetency.user_id == user.id,
                UserCompetency.competency_id == competency.id,
            )
        )

        if user_competency is None:
            user_competency = UserCompetency(
                user_id=user.id,
                competency_id=competency.id,
                current_level=assessed_level,
                target_level=3,
                gap=max(0, 3 - assessed_level),
            )
            db.add(user_competency)
        else:
            user_competency.current_level = assessed_level
            user_competency.gap = max(0, user_competency.target_level - assessed_level)

        updated[name] = {
            "percentage": percentage,
            "level": assessed_level,
            "correct": correct,
            "total": total,
            "gap": user_competency.gap,
        }

    await db.flush()
    return updated
