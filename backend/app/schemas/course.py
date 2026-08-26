import uuid

from pydantic import BaseModel, ConfigDict, Field

from app.models.course import CourseLevel, CourseProvider, CourseType


class CourseCreate(BaseModel):
    external_id: str | None = None
    title: str = Field(min_length=2, max_length=300)
    description: str | None = None
    provider: CourseProvider
    course_type: CourseType = CourseType.COURSE
    level: CourseLevel = CourseLevel.BEGINNER
    duration_hours: float | None = Field(default=None, ge=0)
    language: str = "English"
    department: str | None = None
    url: str | None = None
    thumbnail_url: str | None = None


class CoursePublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    external_id: str | None = None
    title: str
    description: str | None = None
    provider: str
    url: str | None = None
    difficulty: str = "beginner"
    duration_hours: float | None = None
    category: str = "General"
    tags: list[str] = Field(default_factory=list)
    competencies: list[str] = Field(default_factory=list)


class CourseCompetencyOut(BaseModel):
    competency_id: uuid.UUID
    competency: str
    domain: str
    target_level: int
    relevance_score: float


class CourseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    external_id: str | None
    title: str
    description: str | None
    provider: CourseProvider
    course_type: CourseType
    level: CourseLevel
    duration_hours: float | None
    language: str
    department: str | None
    url: str | None
    thumbnail_url: str | None
    is_active: bool
    competencies: list[CourseCompetencyOut] = []


class RecommendationItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    course: CoursePublic
    match_score: float
    reason: str
    competency_gap: float
    priority: str
    matched_gaps: list[str] = Field(default_factory=list)


class CourseCompetencyCreate(BaseModel):
    competency_id: uuid.UUID
    target_level: int = Field(ge=0, le=5)
    relevance_score: float = Field(default=1.0, ge=0, le=1)


class EnrollmentCreate(BaseModel):
    course_id: uuid.UUID


class EnrollmentUpdate(BaseModel):
    status: str | None = None
    progress_percent: float | None = Field(default=None, ge=0, le=100)
    learning_hours: float | None = Field(default=None, ge=0)
