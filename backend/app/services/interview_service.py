from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.interview import Interview
from app.models.user import User
from app.services.embedding_service import chat_json

QUESTION_BANK: dict[str, list[str]] = {
    "default": [
        "Explain stratified sampling and why official surveys use it.",
        "How would you assess the quality of an administrative data source before using it in official statistics?",
        "What is the difference between sampling error and non-sampling error?",
        "How can Python or R support reproducible statistical production?",
        "Describe one ethical obligation of a statistical officer when releasing microdata.",
    ],
    "Machine Learning": [
        "What is the bias-variance tradeoff and why does it matter for official nowcasting models?",
        "When would a national statistical office use machine learning versus a traditional survey estimator?",
        "Explain cross-validation and why a single train/test split can mislead.",
        "How should model outputs be documented so they meet official statistics quality standards?",
        "Give an example of leakage or bias that could harm a government ML application.",
    ],
    "Python": [
        "How would you use Python to clean a large household survey file?",
        "What is the difference between a list, a dict, and a pandas DataFrame for statistical work?",
        "How can you make a Python analysis reproducible for audit?",
        "Explain how you would join two statistical tables in pandas.",
        "What checks would you run after an automated data transformation?",
    ],
    "SQL": [
        "Write in words a SQL query that would count households by state from a survey microdata table.",
        "What is the difference between INNER JOIN and LEFT JOIN in statistical matching?",
        "How would you find duplicate primary keys in a census extract?",
        "Why are window functions useful for time series of official indicators?",
        "How do you protect confidential fields when querying production databases?",
    ],
    "Sampling": [
        "Explain PPS sampling in the context of village selection.",
        "What is a sampling frame and what happens if it is outdated?",
        "How do design weights enter estimation?",
        "Contrast cluster sampling and stratified sampling.",
        "What is non-response bias and how might you adjust for it?",
    ],
}


def _questions_for(topic: str) -> list[str]:
    for key, qs in QUESTION_BANK.items():
        if key.lower() in topic.lower():
            return qs
    return QUESTION_BANK["default"]


async def start_interview(db: AsyncSession, user: User, topic: str, difficulty: str, itype: str, duration: int) -> Interview:
    interview = Interview(
        user_id=user.id,
        topic=topic,
        difficulty=difficulty,
        interview_type=itype,
        duration_minutes=duration,
        status="active",
        questions=_questions_for(topic),
        answers=[],
    )
    db.add(interview)
    await db.commit()
    await db.refresh(interview)
    return interview


async def evaluate_answer(question: str, answer: str) -> dict:
    raw = await chat_json(
        "Score oral answers for official statistics training. Return JSON only: {\"score\": int 0-10, \"feedback\": str}.",
        f"Question: {question}\nAnswer: {answer}",
    )
    score = 6
    feedback = "Answer recorded. Mention definitions, a practical example from survey or administrative data, and a limitation."
    if raw:
        import json
        import re

        try:
            match = re.search(r"\{.*\}", raw, re.S)
            data = json.loads(match.group(0) if match else raw)
            score = max(0, min(10, int(data.get("score", 6))))
            feedback = str(data.get("feedback") or feedback)
        except (json.JSONDecodeError, ValueError, TypeError):
            pass
    else:
        words = set(answer.lower().split())
        keys = set(question.lower().split())
        overlap = len(words & keys)
        score = max(3, min(9, 4 + overlap // 2)) if len(answer.strip()) > 20 else 2
        if len(answer.strip()) < 12:
            feedback = "Too brief. Expand with a definition and an official-statistics example."
    return {"score": score, "feedback": feedback}


async def record_answer(db: AsyncSession, interview: Interview, text: str | None, skipped: bool) -> dict:
    qs = interview.questions or []
    idx = interview.current_question
    if idx >= len(qs) or interview.status != "active":
        return {"status": interview.status, "done": True}

    question = qs[idx]
    if skipped or not (text or "").strip():
        interview.consecutive_skips += 1
        entry = {"question": question, "answer": text or "", "score": 0, "feedback": "Skipped or no response.", "skipped": True}
        if interview.consecutive_skips >= 3:
            interview.status = "terminated"
    else:
        interview.consecutive_skips = 0
        ev = await evaluate_answer(question, text or "")
        entry = {"question": question, "answer": text, "score": ev["score"], "feedback": ev["feedback"], "skipped": False}

    answers = list(interview.answers or [])
    answers.append(entry)
    interview.answers = answers
    interview.current_question = idx + 1
    if interview.current_question >= len(qs) and interview.status == "active":
        await complete_interview(db, interview)
    else:
        await db.commit()
        await db.refresh(interview)
    return {"status": interview.status, "entry": entry, "next_index": interview.current_question}


async def complete_interview(db: AsyncSession, interview: Interview) -> Interview:
    answers = [a for a in (interview.answers or []) if not a.get("skipped")]
    if answers:
        avg10 = sum(float(a.get("score", 0)) for a in answers) / len(answers)
        overall = round(avg10 * 10, 1)
    else:
        overall = 0.0
    interview.overall_score = overall
    interview.status = "completed" if interview.status != "terminated" else "terminated"
    interview.completed_at = datetime.now(timezone.utc)
    high = [a["question"] for a in answers if float(a.get("score", 0)) >= 8]
    low = [a["question"] for a in answers if float(a.get("score", 0)) < 6]
    interview.strengths = high[:4] or ["Attempted the viva"]
    interview.improvements = low[:4] or ["Add more worked examples from official statistics"]
    interview.summary = (
        f"Overall {overall}/100 on {interview.topic}. "
        f"Answered {len(answers)} questions. "
        "Use recommended iGOT/NSTA courses to close remaining gaps."
    )
    await db.commit()
    await db.refresh(interview)
    return interview


async def history_for(db: AsyncSession, user: User) -> list[Interview]:
    rows = (
        await db.execute(
            select(Interview).where(Interview.user_id == user.id).order_by(Interview.created_at.desc())
        )
    ).scalars().all()
    return list(rows)
