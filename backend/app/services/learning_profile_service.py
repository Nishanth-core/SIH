def build_learning_profile(competency_profile) -> dict:
    skill_gaps = []
    competencies = getattr(competency_profile, "competencies", None)

    if competencies:
        for competency in competencies:
            score = getattr(competency, "score", None)
            if score is not None and score < 60:
                name = getattr(competency, "name", None)
                if name:
                    skill_gaps.append(name)

    if not skill_gaps:
        gaps = getattr(competency_profile, "skill_gaps", None) or []
        skill_gaps = [getattr(item, "competency", "") for item in gaps if getattr(item, "gap", 0) > 0]

    return {
        "job_role": getattr(competency_profile, "job_role", ""),
        "experience_years": getattr(competency_profile, "experience_years", 0),
        "skills": [],
        "skill_gaps": skill_gaps,
        "learning_objectives": skill_gaps,
    }
