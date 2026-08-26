from dataclasses import dataclass


@dataclass
class NormalizedIGOTCourse:
    external_id: str
    title: str
    description: str | None
    provider: str
    language: str
    difficulty: str
    url: str | None
    duration_hours: float | None
    competencies: list[str]


def normalize_igot_course(data: dict) -> NormalizedIGOTCourse:
    return NormalizedIGOTCourse(
        external_id=str(data.get("id") or "untitled-course"),
        title=data.get("title", "Untitled Course"),
        description=data.get("description"),
        provider="iGOT Karmayogi",
        language=data.get("language", "English"),
        difficulty=data.get("difficulty", "beginner"),
        url=data.get("url"),
        duration_hours=data.get("duration_hours"),
        competencies=list(data.get("competencies", [])) if isinstance(data.get("competencies", []), list) else [],
    )
