from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db

router = APIRouter(tags=["Health"])


@router.get("/")
async def health_check():
    return {
        "status": "healthy",
        "service": "SIH AI Skill Intelligence Platform",
    }


@router.get("/db")
async def database_health_check(db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(text("SELECT 1"))
        result.scalar_one()
        vector = await db.execute(
            text("SELECT EXISTS (SELECT 1 FROM pg_extension WHERE extname = 'vector')")
        )
        pgvector_enabled = bool(vector.scalar_one())
        return {
            "status": "healthy",
            "database": "connected",
            "pgvector": pgvector_enabled,
        }
    except Exception as exc:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(exc),
        }
