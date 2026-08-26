from app.services.embedding_service import EmbeddingService


async def generate_chunk_embeddings(chunks: list[str]) -> list[list[float]]:
    if not chunks:
        return []
    service = EmbeddingService()
    return service.embed_documents(chunks)


async def generate_query_embedding(query: str) -> list[float]:
    if not query or not query.strip():
        return []
    service = EmbeddingService()
    return service.embed_query(query)
