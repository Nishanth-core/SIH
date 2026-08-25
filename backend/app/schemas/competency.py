from pydantic import BaseModel, Field


class CompetencyPublic(BaseModel):
    id: str
    name: str
    domain: str
    description: str = ""

    model_config = {"from_attributes": True}


class SkillLevelIn(BaseModel):
    name: str
    current_level: int = Field(ge=0, le=5)


class AssessRequest(BaseModel):
    designation: str | None = None
    department: str | None = None
    job_role: str | None = None
    experience_years: int | None = None
    education: str | None = None
    skills: dict[str, int] = Field(default_factory=dict)


class SkillGapItem(BaseModel):
    competency: str
    domain: str
    current_level: int
    target_level: int
    gap: int
    priority: str


class GapResponse(BaseModel):
    overall_competency: int
    skill_gaps: list[SkillGapItem]
    profile: dict
