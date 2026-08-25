from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import settings
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.document import Document
from app.models.user import User
from app.schemas.document import DocumentPublic, RagAnswer, RagQuery
from app.services.rag_service import answer_query, ingest_document

router = APIRouter(tags=["documents"])


@router.post("/documents/upload", response_model=DocumentPublic)
async def upload_document(
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    upload_root = Path(settings.UPLOAD_DIR)
    upload_root.mkdir(parents=True, exist_ok=True)
    ext = Path(file.filename or "file.txt").suffix.lower().lstrip(".") or "txt"
    doc = Document(
        user_id=user.id,
        filename=file.filename or "upload",
        file_type=ext,
        storage_path="",
    )
    db.add(doc)
    await db.flush()
    dest = upload_root / f"{doc.id}_{file.filename}"
    dest.write_bytes(await file.read())
    doc.storage_path = str(dest)
    await db.commit()
    await db.refresh(doc)
    n = await ingest_document(db, doc)
    return DocumentPublic(
        id=doc.id,
        filename=doc.filename,
        file_type=doc.file_type,
        created_at=doc.created_at,
        chunk_count=n,
    )


@router.get("/documents", response_model=list[DocumentPublic])
async def list_documents(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    rows = (
        await db.execute(
            select(Document).options(selectinload(Document.chunks)).where(Document.user_id == user.id)
        )
    ).scalars().unique().all()
    return [
        DocumentPublic(
            id=d.id,
            filename=d.filename,
            file_type=d.file_type,
            created_at=d.created_at,
            chunk_count=len(d.chunks or []),
        )
        for d in rows
    ]


@router.delete("/documents/{document_id}")
async def delete_document(
    document_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc = await db.scalar(select(Document).where(Document.id == document_id, Document.user_id == user.id))
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    path = Path(doc.storage_path)
    if path.exists():
        path.unlink()
    await db.delete(doc)
    await db.commit()
    return {"ok": True}


@router.post("/rag/query", response_model=RagAnswer)
async def rag_query(
    payload: RagQuery,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await answer_query(db, payload.query, payload.document_id, user.id, payload.top_k)
    return RagAnswer(**result)
