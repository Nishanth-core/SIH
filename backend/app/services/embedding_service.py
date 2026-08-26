import hashlib
import math
import re

from app.core.config import settings

DIM = 1024


class EmbeddingService:
    def __init__(self):
        self.client = None
        if settings.cohere_api_key:
            import cohere

            self.client = cohere.ClientV2(api_key=settings.cohere_api_key)

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        if not self.client:
            return _hash_embed(texts)

        response = self.client.embed(
            model=settings.cohere_embed_model,
            texts=texts,
            input_type="search_document",
            embedding_types=["float"],
        )
        return [list(item) for item in response.embeddings.float]

    def embed_query(self, text: str) -> list[float]:
        if not self.client:
            return _hash_embed([text])[0]

        response = self.client.embed(
            model=settings.cohere_embed_model,
            texts=[text],
            input_type="search_query",
            embedding_types=["float"],
        )
        return list(response.embeddings.float[0])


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


def calculate_final_score(rule_score: float, semantic_score: float) -> float:
    return round((rule_score * 0.60) + (semantic_score * 0.40), 2)


def distance_to_similarity(distance: float) -> float:
    similarity = (1 - distance) * 100
    return round(max(0.0, min(similarity, 100.0)), 2)


async def embed_texts(texts: list[str], input_type: str = "search_document") -> list[list[float]]:
    if not texts:
        return []
    if settings.cohere_api_key:
        try:
            import cohere

            client = cohere.ClientV2(api_key=settings.cohere_api_key)
            response = client.embed(
                model=settings.cohere_embed_model,
                texts=texts,
                input_type=input_type,
                embedding_types=["float"],
            )
            return [list(item) for item in response.embeddings.float]
        except Exception:
            return _hash_embed(texts)
    return _hash_embed(texts)


async def chat_json(system: str, user: str) -> str:
    if not settings.cohere_api_key:
        return ""
    try:
        import cohere

        client = cohere.ClientV2(api_key=settings.cohere_api_key)
        res = client.chat(
            model=settings.cohere_chat_model,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        )
        return (res.message.content[0].text or "").strip()
    except Exception:
        return ""
