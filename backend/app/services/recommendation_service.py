from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.competency import Competency
from app.models.course import Course
from app.models.course_competency import CourseCompetency
from app.models.course_enrollment import CourseEnrollment, EnrollmentStatus
from app.models.recommendation import CourseRecommendation
from app.models.user import User
from app.schemas.course import CoursePublic, RecommendationItem
from app.services.competency_service import get_gaps
from app.services.embedding_service import EmbeddingService, calculate_final_score, cosine, distance_to_similarity
from app.services.vector_search_service import build_gap_query, semantic_course_search


@dataclass
class RecommendationCandidate:
    course: Course
    competency_id: object
    competency_name: str
    match_score: float
    priority: str
    reason: str


def calculate_match_score(
    current_level: int,
    required_level: int,
    target_level: int,
    relevance_score: float,
) -> float:
    gap = max(required_level - current_level, 0)

    if gap <= 0:
        gap_score = 20
    else:
        gap_score = min(gap * 20, 60)

    target_score = min(target_level * 8, 40)
    score = (gap_score + target_score) * relevance_score
    return round(min(score, 100), 2)


def calculate_priority(current_level: int, required_level: int) -> str:
    gap = required_level - current_level

    if gap >= 3:
        return "critical"
    if gap == 2:
        return "high"
    if gap == 1:
        return "medium"
    return "low"


def score_course_with_semantics(
    rule_score: float,
    course_embedding: list[float] | None,
    query_embedding: list[float] | None,
) -> float:
    if not course_embedding or not query_embedding:
        return round(float(rule_score), 2)

    similarity = cosine(course_embedding, query_embedding) * 100.0
    return calculate_final_score(float(rule_score), similarity)


def build_reason(competency_name: str, current_level: int, required_level: int, target_level: int) -> str:
    gap = required_level - current_level

    if gap > 0:
        return (
            f"Your current {competency_name} competency is level {current_level}, while your role "
            f"requires level {required_level}. This learning resource targets level {target_level} and "
            f"can help close this gap."
        )

    return (
        f"This learning resource can strengthen your {competency_name} competency and support "
        f"continued professional development."
    )


def validate_ranked_candidates(ranked_candidates: list[dict], existing_courses: list[object]) -> list[dict]:
    valid_ids = set()
    for course in existing_courses:
        raw = getattr(course, "external_id", None) or getattr(course, "id", None)
        if raw is not None:
            valid_ids.add(str(raw))

    cleaned: list[dict] = []
    for item in ranked_candidates:
        course_id = item.get("course_id")
        if course_id is None:
            continue
        if str(course_id) not in valid_ids:
            continue
        cleaned.append(item)

    return cleaned


def _course_public(course: Course) -> CoursePublic:
    names = [cc.competency.name for cc in course.competencies if cc.competency]
    provider = course.provider.value if getattr(course.provider, "value", None) is not None else str(course.provider or "")
    difficulty = course.level.value if getattr(course.level, "value", None) is not None else str(course.level or "beginner")
    category = course.department or (course.course_type.value if getattr(course.course_type, "value", None) is not None else "General")
    tags = [course.department] if course.department else []
    tags.extend([name for name in names if name])
    return CoursePublic(
        id=course.id,
        external_id=course.external_id,
        title=course.title,
        description=course.description,
        provider=provider,
        url=course.url,
        difficulty=difficulty,
        duration_hours=course.duration_hours,
        category=category,
        tags=list(dict.fromkeys(tag for tag in tags if tag)),
        competencies=names,
    )


async def list_courses(db: AsyncSession) -> list[CoursePublic]:
    courses = (
        await db.execute(
            select(Course).options(selectinload(Course.competencies).selectinload(CourseCompetency.competency))
        )
    ).scalars().unique().all()
    return [_course_public(c) for c in courses]


async def recommend_courses(db: AsyncSession, user: User, limit: int = 8) -> list[RecommendationItem]:
    gaps = await get_gaps(db, user)
    gap_map = {g.competency: g for g in gaps.skill_gaps if g.gap > 0}
    if not gap_map:
        return []

    courses = (
        await db.execute(
            select(Course).options(selectinload(Course.competencies).selectinload(CourseCompetency.competency))
        )
    ).scalars().unique().all()

    ranked: list[RecommendationItem] = []
    for course in courses:
        names = [cc.competency.name for cc in course.competencies if cc.competency]
        matched = [name for name in names if name in gap_map]
        if not matched:
            continue

        gap_total = sum(gap_map[name].gap for name in matched)
        relevance_total = sum(
            max(0.0, cc.relevance_score)
            for cc in course.competencies
            if cc.competency and cc.competency.name in gap_map
        )
        priority_rank = {"high": 3, "medium": 2, "none": 1}
        highest_priority = max(
            (gap_map[name].priority for name in matched),
            key=lambda p: priority_rank.get(p, 0),
            default="none",
        )
        score = (gap_total * 12.5) + (relevance_total * 25.0) + priority_rank.get(highest_priority, 0) * 5.0

        reasons = [
            f"{name} is {gap_map[name].gap} level(s) below the target requirement"
            for name in matched
        ]
        why = "Recommended because it directly addresses your biggest skill gaps: " + "; ".join(reasons) + "."
        ranked.append(
            RecommendationItem(
                course=_course_public(course),
                match_score=round(score, 4),
                reason=why,
                competency_gap=float(gap_total),
                priority=highest_priority,
                matched_gaps=matched,
            )
        )

    ranked.sort(key=lambda item: (item.match_score, item.competency_gap), reverse=True)
    return ranked[:limit]


async def generate_ai_recommendations(db: AsyncSession, user_id: str | object, role_name: str | None, limit: int = 8):
    user = await db.get(User, user_id)
    if user is None:
        return []

    gaps = await get_gaps(db, user)
    if not gaps.skill_gaps:
        return []

    completed_result = await db.execute(
        select(CourseEnrollment.course_id).where(
            CourseEnrollment.user_id == user.id,
            CourseEnrollment.status == EnrollmentStatus.COMPLETED,
        )
    )
    completed_course_ids = set(completed_result.scalars().all())

    embedding_service = EmbeddingService()
    recommendations: list[dict] = []

    for gap in gaps.skill_gaps:
        if gap.gap <= 0:
            continue

        query = build_gap_query(
            role_name=role_name or user.designation or "Statistical Officer",
            competency_name=gap.competency,
            current_level=gap.current_level,
            required_level=gap.target_level,
        )
        query_embedding = embedding_service.embed_query(query)
        semantic_results = await semantic_course_search(db, query_embedding, limit=10)

        for course, distance in semantic_results:
            if course.id in completed_course_ids:
                continue

            mapping = None
            for course_competency in course.competencies:
                competency = course_competency.competency
                if competency is not None and competency.name == gap.competency:
                    mapping = course_competency
                    break

            if mapping is None:
                continue

            rule_score = calculate_match_score(
                current_level=gap.current_level,
                required_level=gap.target_level,
                target_level=mapping.target_level,
                relevance_score=float(mapping.relevance_score),
            )
            semantic_score = distance_to_similarity(distance)
            final_score = calculate_final_score(rule_score, semantic_score)
            priority = calculate_priority(gap.current_level, gap.target_level)
            reason = build_reason(
                competency_name=gap.competency,
                current_level=gap.current_level,
                required_level=gap.target_level,
                target_level=mapping.target_level,
            )

            recommendations.append(
                {
                    "course": course,
                    "competency_id": mapping.competency_id,
                    "competency_name": gap.competency,
                    "match_score": final_score,
                    "priority": priority,
                    "reason": reason,
                    "semantic_score": semantic_score,
                    "rule_score": rule_score,
                }
            )

    unique: dict[object, dict] = {}
    for recommendation in recommendations:
        course_id = recommendation["course"].id
        existing = unique.get(course_id)
        if existing is None or recommendation["match_score"] > existing["match_score"]:
            unique[course_id] = recommendation

    ranked = sorted(list(unique.values()), key=lambda item: item["match_score"], reverse=True)
    return ranked[:limit]


async def generate_recommendations_for_user(db: AsyncSession, user: User, limit: int = 8) -> list[CourseRecommendation]:
    role_name = None
    if getattr(user, "job_role", None) is not None:
        role_name = user.job_role.name
    elif getattr(user, "designation", None):
        role_name = user.designation
    if not role_name:
        role_name = "Statistical Officer"

    candidates = await generate_ai_recommendations(db, user.id, role_name, limit=limit)
    saved: list[CourseRecommendation] = []
    for candidate in candidates:
        row = CourseRecommendation(
            user_id=user.id,
            course_id=candidate["course"].id,
            competency_id=candidate["competency_id"],
            match_score=candidate["match_score"],
            priority=candidate["priority"],
            reason=candidate["reason"],
            status="recommended",
        )
        db.add(row)
        await db.flush()
        saved.append(row)

    if saved:
        await db.commit()
    return saved
