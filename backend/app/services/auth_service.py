import uuid
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import (
    UserRole,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    hash_token,
    verify_password,
)
from app.models.user import RefreshSession, User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse


def _token_response(user: User, refresh_token: str) -> TokenResponse:
    access = create_access_token(subject=str(user.id), role=user.role)
    return TokenResponse(
        access_token=access,
        refresh_token=refresh_token,
        expires_in=settings.access_token_expire_minutes * 60,
        role=UserRole(user.role),
    )


async def _issue_session(db: AsyncSession, user: User) -> TokenResponse:
    session = RefreshSession(
        user_id=user.id,
        token_hash="pending",
        expires_at=datetime.now(timezone.utc),
        revoked=False,
    )
    db.add(session)
    await db.flush()
    refresh, expires_at = create_refresh_token(subject=str(user.id), session_id=str(session.id))
    session.token_hash = hash_token(refresh)
    session.expires_at = expires_at
    await db.commit()
    return _token_response(user, refresh)


async def register_user(db: AsyncSession, payload: RegisterRequest) -> TokenResponse:
    existing = await db.scalar(select(User).where(User.email == payload.email.lower()))
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
    user = User(
        email=payload.email.lower(),
        password_hash=hash_password(payload.password),
        name=payload.name,
        designation=payload.designation,
        department=payload.department,
        job_role=payload.job_role or payload.designation,
        experience_years=payload.experience_years,
        education=payload.education,
        role=UserRole.LEARNER.value,
    )
    db.add(user)
    await db.flush()
    return await _issue_session(db, user)


async def login_user(db: AsyncSession, payload: LoginRequest) -> TokenResponse:
    user = await db.scalar(select(User).where(User.email == payload.email.lower()))
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account disabled")
    return await _issue_session(db, user)


async def _get_valid_session(db: AsyncSession, refresh_token: str) -> tuple[User, RefreshSession]:
    payload = decode_token(refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")
    try:
        session_id = uuid.UUID(str(payload.get("sid")))
        user_id = uuid.UUID(str(payload.get("sub")))
    except (ValueError, TypeError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")
    session = await db.scalar(select(RefreshSession).where(RefreshSession.id == session_id))
    if (
        not session
        or session.user_id != user_id
        or session.revoked
        or session.token_hash != hash_token(refresh_token)
        or session.expires_at < datetime.now(timezone.utc)
    ):
        if session and not session.revoked:
            session.revoked = True
            await db.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token expired or reused")
    user = await db.scalar(select(User).where(User.id == user_id))
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user, session


async def rotate_refresh(db: AsyncSession, refresh_token: str) -> TokenResponse:
    user, old_session = await _get_valid_session(db, refresh_token)
    old_session.revoked = True
    new_session = RefreshSession(
        user_id=user.id,
        token_hash="pending",
        expires_at=datetime.now(timezone.utc),
        revoked=False,
    )
    db.add(new_session)
    await db.flush()
    old_session.replaced_by_id = new_session.id
    refresh, expires_at = create_refresh_token(subject=str(user.id), session_id=str(new_session.id))
    new_session.token_hash = hash_token(refresh)
    new_session.expires_at = expires_at
    await db.commit()
    return _token_response(user, refresh)


async def logout_session(db: AsyncSession, refresh_token: str) -> None:
    payload = decode_token(refresh_token)
    if not payload or payload.get("type") != "refresh":
        return
    try:
        session_id = uuid.UUID(str(payload.get("sid")))
    except (ValueError, TypeError):
        return
    session = await db.scalar(select(RefreshSession).where(RefreshSession.id == session_id))
    if session:
        session.revoked = True
        await db.commit()
