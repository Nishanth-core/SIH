import uuid

from pydantic import BaseModel, ConfigDict


class RecommendationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID

    course_id: uuid.UUID
    course_title: str

    competency_id: uuid.UUID | None
    competency_name: str | None

    match_score: float
    priority: str
    reason: str


class SkillGapSummary(BaseModel):
    skill: str
    score: int


class GroundedRecommendationItem(BaseModel):
    course_id: str
    title: str
    domain: str
    priority: int
    relevance_score: float
    reason: str
    course_url: str | None = None


class GroundedRecommendationPayload(BaseModel):
    learner: dict
    skill_gaps: list[SkillGapSummary]
    recommendations: list[GroundedRecommendationItem]
