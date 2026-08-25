from pydantic import BaseModel


class CoursePublic(BaseModel):
    id: str
    external_id: str
    title: str
    description: str
    provider: str
    url: str
    difficulty: str
    duration_hours: float
    category: str
    tags: list[str] = []
    competencies: list[str] = []

    model_config = {"from_attributes": True}


class RecommendationItem(BaseModel):
    course: CoursePublic
    score: float
    reason: str
    matched_gaps: list[str]
