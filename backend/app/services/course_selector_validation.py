def validate_course_selection(result: dict, candidates: list[dict], max_recommendations: int):
    if not isinstance(result, dict):
        raise ValueError("LLM response must be an object")

    recommendations = result.get("recommendations")
    if not isinstance(recommendations, list):
        raise ValueError("Missing recommendations")
    if len(recommendations) > max_recommendations:
        raise ValueError("Too many recommendations")

    candidate_ids = {str(course["course_id"]) for course in candidates}
    seen: set[str] = set()

    for recommendation in recommendations:
        if not isinstance(recommendation, dict):
            raise ValueError("Recommendation entries must be objects")

        course_id = str(recommendation.get("course_id"))
        if course_id not in candidate_ids:
            raise ValueError(f"LLM selected invalid course_id: {course_id}")
        if course_id in seen:
            raise ValueError(f"Duplicate course_id: {course_id}")
        seen.add(course_id)

        priority = recommendation.get("priority")
        if not isinstance(priority, int):
            raise ValueError("Invalid priority")

        relevance_score = recommendation.get("relevance_score")
        if not isinstance(relevance_score, (int, float)):
            raise ValueError("Invalid relevance_score")
        if not 0 <= float(relevance_score) <= 100:
            raise ValueError("relevance_score must be between 0 and 100")

        reason = recommendation.get("reason")
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError("Recommendation reason is required")

    return recommendations
