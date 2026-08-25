from collections import defaultdict

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.competency import Competency, JobRole, RoleCompetencyTarget
from app.models.user import User
from app.schemas.competency import (
    LEVEL_SCALE,
    AssessRequest,
    CompetencyPublic,
    GapResponse,
    JobRoleDetail,
    JobRolePublic,
)
from app.services.competency_service import assess_user, get_gaps

router = APIRouter(tags=["Competencies"])


@router.get("/competencies", response_model=list[CompetencyPublic])
async def list_competencies(db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(Competency).order_by(Competency.domain, Competency.name))).scalars().all()
    return rows


@router.get("/competencies/framework")
async def competency_framework(db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(Competency).order_by(Competency.domain, Competency.name))).scalars().all()
    grouped: dict[str, list] = defaultdict(list)
    for item in rows:
        grouped[item.domain].append(CompetencyPublic.model_validate(item).model_dump())
    return {"scale": LEVEL_SCALE, "domains": grouped}


@router.get("/competencies/me", response_model=GapResponse)
async def my_competencies(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await get_gaps(db, user)


@router.post("/competencies/assess", response_model=GapResponse)
async def assess(
    payload: AssessRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await assess_user(db, user, payload)


@router.get("/competencies/gaps", response_model=GapResponse)
async def gaps(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await get_gaps(db, user)


@router.get("/roles", response_model=list[JobRolePublic])
async def list_roles(db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(JobRole).order_by(JobRole.name))).scalars().all()
    return rows


@router.get("/roles/{role_id}", response_model=JobRoleDetail)
async def get_role(role_id: UUID, db: AsyncSession = Depends(get_db)):
    role = await db.scalar(
        select(JobRole)
        .options(selectinload(JobRole.targets).selectinload(RoleCompetencyTarget.competency))
        .where(JobRole.id == role_id)
    )
    if not role:
        raise HTTPException(status_code=404, detail="Job role not found")
    return JobRoleDetail(
        id=role.id,
        name=role.name,
        description=role.description,
        targets=[
            {
                "competency": t.competency.name if t.competency else None,
                "domain": t.competency.domain if t.competency else None,
                "target_level": t.target_level,
            }
            for t in role.targets
        ],
    )
