import json
import re
from difflib import get_close_matches

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import Document, DocumentChunk
from app.services.embedding_service import chat_json, cosine, embed_texts
from app.utils.document_parser import extract_text
from app.utils.text_chunker import chunk_text

CANONICAL_COMPETENCY_ALIASES = {
    "sampling": "Sampling",
    "sampling methods": "Sampling",
    "survey design": "Survey Design",
    "sample survey": "Survey Design",
    "statistics": "Statistics",
    "data analysis": "Statistics",
    "data quality": "Data Quality Frameworks",
    "data quality frameworks": "Data Quality Frameworks",
    "data visualization": "Data Visualization",
    "visualization": "Data Visualization",
    "python": "Python",
    "sql": "SQL",
    "ai/ml": "AI/ML",
    "machine learning": "AI/ML",
    "decision making": "Decision Making",
    "ethics": "Ethics",
    "general knowledge": "Statistics",
}


def _normalize_competency_name(raw: object, canonical_names: list[str] | None = None) -> str:
    candidate = str(raw or "").strip()
    if not candidate:
        return "Statistics"

    fallback_lookup = sorted(set(CANONICAL_COMPETENCY_ALIASES.values()))
    lookup = canonical_names or fallback_lookup
    normalized = re.sub(r"[^a-z0-9]+", " ", candidate.lower()).strip()

    exact = next((name for name in lookup if name.lower() == candidate.lower()), None)
    if exact:
        return exact

    alias_match = CANONICAL_COMPETENCY_ALIASES.get(normalized)
    if alias_match:
        return alias_match if not canonical_names else next((name for name in canonical_names if name.lower() == alias_match.lower()), alias_match)

    matches = get_close_matches(candidate, lookup, n=1, cutoff=0.5)
    if matches:
        return matches[0]

    for name in lookup:
        if normalized in name.lower() or name.lower() in normalized:
            return name

    return lookup[0] if lookup else "Statistics"


def _normalize_question_competency(question: dict, canonical_names: list[str] | None = None) -> dict:
    question = dict(question)
    question["competency"] = _normalize_competency_name(question.get("competency"), canonical_names)
    return question


async def ingest_document(db: AsyncSession, document: Document) -> int:
    text = extract_text(document.storage_path, document.file_type)
    pieces = chunk_text(text)
    if not pieces:
        pieces = ["No extractable text was found in this file."]
    vectors = await embed_texts(pieces, input_type="search_document")
    for i, (content, vec) in enumerate(zip(pieces, vectors)):
        db.add(
            DocumentChunk(
                document_id=document.id,
                content=content,
                embedding=vec,
                page_number=i + 1,
                extra={"chunk_index": i},
            )
        )
    await db.commit()
    return len(pieces)


async def retrieve(db: AsyncSession, query: str, document_id: str | None, user_id: str, top_k: int = 5):
    q_vec = (await embed_texts([query], input_type="search_query"))[0]
    stmt = select(DocumentChunk).join(Document, DocumentChunk.document_id == Document.id).where(Document.user_id == user_id)
    if document_id:
        stmt = stmt.where(DocumentChunk.document_id == document_id)
    chunks = (await db.execute(stmt)).scalars().all()
    scored = []
    for ch in chunks:
        score = cosine(q_vec, ch.embedding or [])
        scored.append((score, ch))
    scored.sort(key=lambda x: x[0], reverse=True)
    return scored[:top_k]


async def answer_query(db: AsyncSession, query: str, document_id: str | None, user_id: str, top_k: int = 5) -> dict:
    hits = await retrieve(db, query, document_id, user_id, top_k)
    sources = [{"chunk_id": ch.id, "page": ch.page_number, "score": round(s, 4), "content": ch.content[:400]} for s, ch in hits]
    context = "\n\n".join(ch.content for _, ch in hits) or "No relevant passages."
    llm = await chat_json(
        "Answer only from the provided learning material. If the answer is not in the material, say you cannot find it.",
        f"Material:\n{context}\n\nQuestion: {query}",
    )
    if llm.strip():
        answer = llm.strip()
    else:
        answer = (
            "Grounded summary from retrieved material:\n\n" + context[:1200]
            if hits
            else "No matching passages were found in your uploaded documents."
        )
    return {"answer": answer, "sources": sources}


def _fallback_mcqs(chunks: list[str], n: int, canonical_competencies: list[str] | None = None) -> list[dict]:
    sentences: list[str] = []
    for ch in chunks:
        sentences.extend(re.split(r"(?<=[.!?])\s+", ch))
    sentences = [s.strip() for s in sentences if 40 < len(s.strip()) < 240]
    questions: list[dict] = []
    distractors_pool = [
        "It is not used in official statistics.",
        "It only applies to private-sector datasets.",
        "It replaces the need for sampling frames.",
        "It is unrelated to data quality.",
        "It is used only for qualitative interviews.",
        "It eliminates all measurement error.",
    ]
    for i, sent in enumerate(sentences[:n]):
        words = [w for w in re.findall(r"[A-Za-z][A-Za-z\-]{4,}", sent)]
        key = words[min(2, len(words) - 1)] if words else "concept"
        base_competency = "Sampling" if "sampling" in sent.lower() else "Statistics"
        stem = sent
        correct = f"It relates to: {sent[:110]}"
        options = [correct, distractors_pool[i % len(distractors_pool)], distractors_pool[(i + 1) % len(distractors_pool)], distractors_pool[(i + 2) % len(distractors_pool)]]
        question = {
            "question": f"Based on the uploaded material, which statement best reflects this idea about {key}?",
            "options": options,
            "correct_answer": 0,
            "explanation": stem,
            "competency": base_competency,
        }
        questions.append(_normalize_question_competency(question, canonical_competencies))
    while len(questions) < n:
        question = {
            "question": "What is the recommended way to use this learning material?",
            "options": [
                "Study the uploaded content and apply it to official statistical work",
                "Ignore quality frameworks",
                "Invent course titles not in the catalogue",
                "Skip competency mapping",
            ],
            "correct_answer": 0,
            "explanation": "Assessments are generated from your uploaded files so you can self-evaluate against that material.",
            "competency": "Statistics",
        }
        questions.append(_normalize_question_competency(question, canonical_competencies))
    return questions[:n]


async def generate_mcqs_from_chunks(
    chunks: list[str],
    n: int,
    canonical_competencies: list[str] | None = None,
) -> list[dict]:
    if canonical_competencies is None:
        canonical_competencies = sorted(set(CANONICAL_COMPETENCY_ALIASES.values()))
    context = "\n\n".join(chunks[:8])[:8000]
    raw = await chat_json(
        "You generate MCQs strictly from the provided material. Return JSON only.",
        (
            f"Create {n} multiple-choice questions from this learning material. "
            "Every question must include the competency being assessed as a concise skill name grounded in the material. "
            'Return a JSON object: {"questions":[{"question":str,"options":[str,str,str,str],"correct_answer":int,"explanation":str,"competency":str}]}. '
            "correct_answer is the 0-based index of the right option.\n\n"
            f"MATERIAL:\n{context}"
        ),
    )
    if raw:
        try:
            match = re.search(r"\{.*\}", raw, re.S)
            data = json.loads(match.group(0) if match else raw)
            qs = data.get("questions", data if isinstance(data, list) else [])
            cleaned = []
            for q in qs:
                opts = list(q.get("options") or [])
                if len(opts) < 2:
                    continue
                while len(opts) < 4:
                    opts.append("None of the above")
                question = {
                    "question": q.get("question", ""),
                    "options": opts[:4],
                    "correct_answer": int(q.get("correct_answer", 0)),
                    "explanation": q.get("explanation", ""),
                    "competency": q.get("competency") or "Statistics",
                }
                cleaned.append(_normalize_question_competency(question, canonical_competencies))
            if cleaned:
                return cleaned[:n]
        except (json.JSONDecodeError, ValueError, TypeError):
            pass
    return _fallback_mcqs(chunks, n, canonical_competencies)
