from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import DocumentChunk


async def search_document_chunks(
    db: AsyncSession,
    material_id,
    query_embedding: list[float],
    limit: int = 5,
):
    stmt = select(DocumentChunk).where(
        DocumentChunk.document_id == material_id,
        DocumentChunk.embedding.is_not(None),
    )
    result = await db.execute(stmt)
    rows = result.scalars().all()

    scored = []
    for chunk in rows:
        emb = chunk.embedding or []
        if not emb:
            continue
        dot = sum(a * b for a, b in zip(query_embedding, emb))
        norm_q = sum(v * v for v in query_embedding) ** 0.5 or 1.0
        norm_c = sum(v * v for v in emb) ** 0.5 or 1.0
        similarity = dot / (norm_q * norm_c)
        scored.append((float(similarity), chunk))

    scored.sort(key=lambda x: x[0], reverse=True)
    return scored[:limit]
