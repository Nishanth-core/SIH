from pydantic import BaseModel


class StartInterviewRequest(BaseModel):
    topic: str
    difficulty: str = "Adaptive"
    type: str = "Technical Interview"
    duration_minutes: int = 10


class InterviewAnswerRequest(BaseModel):
    answer: str | None = None
    skipped: bool = False


class InterviewPublic(BaseModel):
    id: str
    interview_id: str | None = None
    topic: str
    difficulty: str
    interview_type: str
    duration_minutes: int
    status: str
    current_question: int
    questions: list[str]
    answers: list[dict] = []
    overall_score: float | None = None
    strengths: list[str] = []
    improvements: list[str] = []
    summary: str | None = None
