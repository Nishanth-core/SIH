from collections import defaultdict

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.competency import UserCompetency
from app.models.course import Course
from app.models.interview import Interview
from app.models.user import User
from app.services.competency_service import get_gaps
from app.services.recommendation_service import recommend_courses


async def learner_dashboard(db: AsyncSession, user: User) -> dict:
    gaps = await get_gaps(db, user)
    recs = await recommend_courses(db, user, limit=5)
    interviews = (
        await db.execute(select(Interview).where(Interview.user_id == user.id))
    ).scalars().all()
    scores = [i.overall_score for i in interviews if i.overall_score is not None]
    avg = round(sum(scores) / len(scores), 1) if scores else 0
    topic_map: dict[str, list[float]] = defaultdict(list)
    for i in interviews:
        if i.overall_score is not None:
            topic_map[i.topic].append(i.overall_score)
    topic_performance = [
        {"topic": t, "score": round(sum(v) / len(v), 1), "interviews": len(v)} for t, v in topic_map.items()
    ]
    return {
        "user": {"id": user.id, "name": user.name, "email": user.email, "careerGoal": user.career_goal, "currentLevel": user.current_level},
        "metrics": {
            "interviews": len(interviews),
            "averageScore": avg,
            "currentLevel": user.current_level,
            "learningHours": round(sum(r.course.duration_hours for r in recs), 1),
            "overallCompetency": gaps.overall_competency,
        },
        "skill_gaps": [g.model_dump() for g in gaps.skill_gaps if g.gap > 0][:8],
        "recommendations": [r.model_dump() for r in recs],
        "topicPerformance": topic_performance,
    }


async def admin_dashboard(db: AsyncSession) -> dict:
    user_count = await db.scalar(select(func.count()).select_from(User))
    interview_count = await db.scalar(select(func.count()).select_from(Interview))
    course_count = await db.scalar(select(func.count()).select_from(Course))
    rows = (
        await db.execute(
            select(UserCompetency).options(selectinload(UserCompetency.competency))
        )
    ).scalars().all()
    dist: dict[str, dict] = defaultdict(lambda: {"sum_gap": 0, "n": 0, "domain": ""})
    for uc in rows:
        name = uc.competency.name if uc.competency else "Unknown"
        dist[name]["sum_gap"] += uc.gap
        dist[name]["n"] += 1
        dist[name]["domain"] = uc.competency.domain if uc.competency else ""
    competency_distribution = [
        {
            "competency": name,
            "domain": v["domain"],
            "avg_gap": round(v["sum_gap"] / v["n"], 2) if v["n"] else 0,
            "learners": v["n"],
        }
        for name, v in dist.items()
    ]
    competency_distribution.sort(key=lambda x: x["avg_gap"], reverse=True)
    return {
        "total_users": user_count or 0,
        "total_interviews": interview_count or 0,
        "catalogue_courses": course_count or 0,
        "competency_distribution": competency_distribution[:20],
        "emerging_skill_requirements": [c["competency"] for c in competency_distribution[:5]],
    }
