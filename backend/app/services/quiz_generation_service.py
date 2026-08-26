import json
import os
import re

from app.core.config import settings


class QuizGenerationService:
    def __init__(self):
        self.client = None
        api_key = os.getenv("COHERE_API_KEY") or getattr(settings, "cohere_api_key", None)
        if api_key:
            try:
                import cohere

                self.client = cohere.ClientV2(api_key=api_key)
            except Exception:
                self.client = None

    def generate_mcqs(self, context: str, question_count: int, difficulty: str):
        if self.client:
            try:
                prompt = f"""
You are an AI assessment engine for government capacity building.

Generate exactly {question_count} multiple-choice questions based ONLY on the supplied learning material.

Difficulty: {difficulty}

STRICT REQUIREMENTS:
1. Every question must be answerable using the supplied context.
2. Do not use outside knowledge.
3. Do not invent facts.
4. Questions should test understanding, not merely copy sentences.
5. Each question must have exactly four options.
6. Exactly one option must be correct.
7. Avoid ambiguous questions.
8. Avoid duplicate questions.
9. Provide a concise explanation.
10. Return valid JSON only.
11. Do not return markdown.
12. correct_option must be an integer from 0 to 3.
13. Each question must include a source_chunk_index integer corresponding to the numbered context sections.

Return exactly this structure:
[
  {{
    "question": "Question text",
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "correct_option": 0,
    "explanation": "Explanation",
    "source_chunk_index": 0
  }}
]

LEARNING MATERIAL:
{context}
"""
                response = self.client.chat(
                    model="command-r",
                    messages=[{"role": "user", "content": prompt}],
                )
                content = response.message.content[0].text
                data = json.loads(content)
                if isinstance(data, list):
                    return data[:question_count]
            except Exception:
                pass

        return _fallback_mcqs(context, question_count)


def _infer_competency(context: str, fallback: str = "Statistics") -> str:
    lower = context.lower()
    if "sampling" in lower or "survey" in lower or "population" in lower:
        return "Sampling"
    if "data analysis" in lower or "analysis" in lower or "dataset" in lower:
        return "Statistics"
    if "sql" in lower or "database" in lower or "query" in lower:
        return "SQL"
    if "python" in lower or "code" in lower or "automation" in lower:
        return "Python"
    if "interpret" in lower or "visual" in lower or "report" in lower:
        return "Data Visualization"
    if "ai" in lower or "ml" in lower or "machine learning" in lower:
        return "AI/ML"
    return fallback


def _fallback_mcqs(context: str, question_count: int) -> list[dict]:
    source_sections = [s.strip() for s in re.split(r"(?i)SOURCE CHUNK\s*\d+", context) if s.strip()]
    if not source_sections:
        source_sections = [
            "Sampling is the process of selecting a subset of units from a population.",
            "Simple random sampling gives every unit an equal chance of selection.",
            "Stratified sampling divides a population into groups called strata before sampling.",
        ]

    questions = []
    for i in range(min(question_count, len(source_sections))):
        sentence = source_sections[i]
        words = re.findall(r"[A-Za-z][A-Za-z-]{3,}", sentence)
        key = words[0].capitalize() if words else "Sampling"
        options = [
            sentence,
            "A generic statement unrelated to the material.",
            "A method that ignores the population structure.",
            "An approach that removes the need for selection.",
        ]
        questions.append(
            {
                "question": f"Which statement best reflects the concept described in the material about {key}?",
                "options": options,
                "correct_option": 0,
                "explanation": sentence,
                "source_chunk_index": i,
                "competency": _infer_competency(context, key),
            }
        )

    while len(questions) < question_count:
        questions.append(
            {
                "question": "What is the recommended way to use this learning material?",
                "options": [
                    "Study the uploaded content and apply it to official statistical work.",
                    "Ignore quality frameworks.",
                    "Invent course titles not in the catalogue.",
                    "Skip competency mapping.",
                ],
                "correct_option": 0,
                "explanation": "The material should be used as the source for the concept being assessed.",
                "source_chunk_index": 0,
                "competency": _infer_competency(context, "Statistics"),
            }
        )

    return questions[:question_count]
