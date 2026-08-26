from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import Document
from app.services.rag_service import ingest_document


async def process_material(db: AsyncSession, material: Document):
    if not material.storage_path:
        raise ValueError("Material has no storage path")

    try:
        chunk_count = await ingest_document(db, material)
        return chunk_count
    except Exception:
        raise
