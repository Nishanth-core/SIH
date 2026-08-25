from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.competency import Competency
from app.models.user import User
from app.schemas.competency import AssessRequest, CompetencyPublic, GapResponse
from app.services.competency_service import assess_user, get_gaps

router = APIRouter(prefix="/competencies", tags=["competencies"])


@router.get("", response_model=list[CompetencyPublic])
async def list_competencies(db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(Competency).order_by(Competency.domain, Competency.name))).scalars().all()
    return rows


@router.get("/me", response_model=GapResponse)
async def my_competencies(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await get_gaps(db, user)


@router.post("/assess", response_model=GapResponse)
async def assess(
    payload: AssessRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await assess_user(db, user, payload)


@router.get("/gaps", response_model=GapResponse)
async def gaps(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await get_gaps(db, user)
