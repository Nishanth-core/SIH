import json
import os

try:
    import cohere
except Exception:  # pragma: no cover
    cohere = None


class CourseSelectorService:
    def __init__(self, _api_key: str | None = None):
        api_key = _api_key or os.getenv("COHERE_API_KEY") or getattr(__import__('app.core.config', fromlist=['settings']).settings, 'cohere_api_key', None)
        if not api_key or cohere is None:
            self.client = None
            return

        self.client = cohere.ClientV2(api_key=api_key)

    def select_courses(self, user_profile: dict, candidates: list[dict], max_recommendations: int = 5):
        candidate_text = []
        for index, course in enumerate(candidates):
            candidate_text.append(
                f"""
CANDIDATE {index}
course_id: {course['course_id']}
title: {course['title']}
domain: {course['domain']}
description: {course['description']}
""".strip()
            )

        prompt = f"""
You are an AI learning-path recommendation engine for India's Official Statistical System.

Your task is to select the most relevant courses for the learner.

IMPORTANT:
You may ONLY recommend courses from the supplied candidate list.
You MUST NOT invent course IDs, titles, URLs, descriptions, or courses outside the list.

Learner profile:
{json.dumps(user_profile, indent=2)}

Candidate courses:
{'\n\n'.join(candidate_text)}

Select at most {max_recommendations} courses.
Prioritize courses that address the learner's identified competency gaps.

Return valid JSON only.

Format:
{{
  "recommendations": [
    {{
      "course_id": "EXACT_ID_FROM_CANDIDATES",
      "priority": 1,
      "reason": "Why this course addresses the learner's gap",
      "relevance_score": 95
    }}
  ]
}}

Rules:
- course_id MUST exactly match a candidate.
- priority starts at 1.
- relevance_score must be between 0 and 100.
- Do not recommend duplicate courses.
- Do not include courses outside the candidate list.
""".strip()

        if self.client is None:
            fallback = {
                "recommendations": []
            }
            for idx, course in enumerate(candidates[:max_recommendations], start=1):
                fallback["recommendations"].append(
                    {
                        "course_id": str(course["course_id"]),
                        "priority": idx,
                        "reason": "Selected from the highest-similarity candidate set using the grounded database records.",
                        "relevance_score": max(70, min(100, int(round(course.get("similarity", 0.5) * 100)))),
                    }
                )
            return fallback

        response = self.client.chat(
            model="command-r",
            messages=[{"role": "user", "content": prompt}],
        )
        content = response.message.content[0].text
        return json.loads(content)
