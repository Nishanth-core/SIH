import hashlib
import math
import re

from app.core.config import settings

DIM = 256


def _hash_embed(texts: list[str]) -> list[list[float]]:
    vectors: list[list[float]] = []
    for text in texts:
        vec = [0.0] * DIM
        tokens = re.findall(r"[a-z0-9]+", text.lower())
        if not tokens:
            vectors.append(vec)
            continue
        for tok in tokens:
            h = int(hashlib.md5(tok.encode()).hexdigest(), 16)
            idx = h % DIM
            sign = 1.0 if (h // DIM) % 2 == 0 else -1.0
            vec[idx] += sign
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        vectors.append([v / norm for v in vec])
    return vectors


def cosine(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a)) or 1.0
    nb = math.sqrt(sum(y * y for y in b)) or 1.0
    return dot / (na * nb)


async def embed_texts(texts: list[str], input_type: str = "search_document") -> list[list[float]]:
    if not texts:
        return []
    if settings.COHERE_API_KEY:
        try:
            import cohere

            client = cohere.Client(api_key=settings.COHERE_API_KEY)
            res = client.embed(
                texts=texts,
                model=settings.COHERE_EMBED_MODEL,
                input_type=input_type,
            )
            return [list(v) for v in res.embeddings]
        except Exception:
            return _hash_embed(texts)
    return _hash_embed(texts)


async def chat_json(system: str, user: str) -> str:
    if not settings.COHERE_API_KEY:
        return ""
    try:
        import cohere

        client = cohere.Client(api_key=settings.COHERE_API_KEY)
        res = client.chat(
            model=settings.COHERE_CHAT_MODEL,
            preamble=system,
            message=user,
        )
        return (res.text or "").strip()
    except Exception:
        return ""
