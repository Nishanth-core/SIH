from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


LEVEL_SCALE = {
    0: "None",
    1: "Awareness",
    2: "Basic",
    3: "Working",
    4: "Proficient",
    5: "Expert",
}


class CompetencyPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    domain: str
    description: str


class JobRolePublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: str


class JobRoleDetail(JobRolePublic):
    targets: list[dict]


class SkillInput(BaseModel):
    name: str
    current_level: int = Field(ge=0, le=5)


class AssessRequest(BaseModel):
    job_role: str | None = None
    designation: str | None = None
    department: str | None = None
    experience_years: int | None = Field(default=None, ge=0, le=60)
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
    job_role: str | None
    skill_gaps: list[SkillGapItem]
    by_domain: dict[str, list[SkillGapItem]]
    profile: dict
