from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.competency import SkillGapItem
from app.schemas.course import RecommendationItem


class GenerateAssessmentRequest(BaseModel):
    document_id: str
    num_questions: int = Field(default=5, ge=1, le=15)
    title: str | None = None


class QuestionPublic(BaseModel):
    question: str
    options: list[str]
    explanation: str | None = None


class AssessmentPublic(BaseModel):
    id: UUID
    title: str
    document_id: UUID | None = None
    questions: list[QuestionPublic]


class SubmitAssessmentRequest(BaseModel):
    answers: list[int]


class CompetencyUpdate(BaseModel):
    competency: str
    score_percentage: float
    current_level: int
    target_level: int
    gap: int


class AssessmentResult(BaseModel):
    assessment_id: UUID
    score: float
    correct: int
    incorrect: int
    percentage: float
    feedback: str
    details: list[dict]
    competency_updates: list[CompetencyUpdate] = Field(default_factory=list)
    skill_gaps: list[SkillGapItem] = Field(default_factory=list)
    recommended_courses: list[RecommendationItem] = Field(default_factory=list)


class MaterialUploadResponse(BaseModel):
    id: UUID
    filename: str
    file_type: str
    status: str = "uploaded"


class MaterialProcessResponse(BaseModel):
    material_id: UUID
    status: str
    chunks_created: int


class GenerateQuizRequest(BaseModel):
    document_id: str
    question_count: int = Field(default=10, ge=1, le=30)
    difficulty: str = Field(default="medium")


class QuizAnswer(BaseModel):
    question_id: UUID
    selected_option: int = Field(ge=0, le=3)


class SubmitQuizRequest(BaseModel):
    answers: list[QuizAnswer]


class QuizQuestionResponse(BaseModel):
    id: UUID
    question_text: str
    options: list[str]


class QuizResponse(BaseModel):
    id: UUID
    title: str
    difficulty: str
    question_count: int
    questions: list[QuizQuestionResponse]


class QuizResultResponse(BaseModel):
    attempt_id: UUID
    score: int
    total_questions: int
    correct_answers: int
