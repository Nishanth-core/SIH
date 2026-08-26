from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.services.igot_sync_service import sync_igot_courses

router = APIRouter(prefix="/igot", tags=["iGOT"])


@router.post("/sync")
async def sync_courses(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        return await sync_igot_courses(db)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"iGOT synchronization failed: {exc}") from exc
