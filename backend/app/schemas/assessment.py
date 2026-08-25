from pydantic import BaseModel, Field


class GenerateAssessmentRequest(BaseModel):
    document_id: str
    num_questions: int = Field(default=5, ge=1, le=15)
    title: str | None = None


class QuestionPublic(BaseModel):
    question: str
    options: list[str]
    explanation: str | None = None


class AssessmentPublic(BaseModel):
    id: str
    title: str
    document_id: str | None = None
    questions: list[QuestionPublic]


class SubmitAssessmentRequest(BaseModel):
    answers: list[int]


class AssessmentResult(BaseModel):
    assessment_id: str
    score: float
    correct: int
    incorrect: int
    percentage: float
    feedback: str
    details: list[dict]
