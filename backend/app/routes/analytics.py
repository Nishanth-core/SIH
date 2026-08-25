from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_admin_user, get_current_user
from app.models.user import User
from app.services.analytics_service import admin_dashboard, learner_dashboard

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/dashboard")
async def dashboard(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await learner_dashboard(db, user)


@router.get("/admin")
async def admin(user: User = Depends(get_admin_user), db: AsyncSession = Depends(get_db)):
    return await admin_dashboard(db)
