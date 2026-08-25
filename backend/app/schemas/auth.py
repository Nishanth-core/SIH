from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field

from app.core.security import UserRole


class RegisterRequest(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    designation: str | None = None
    department: str | None = None
    job_role: str | None = None
    experience_years: int = Field(default=0, ge=0, le=50)
    education: str | None = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


class LogoutRequest(BaseModel):
    refresh_token: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    role: UserRole


class UserPublic(BaseModel):
    id: UUID
    email: EmailStr
    name: str
    designation: str | None = None
    department: str | None = None
    job_role: str | None = None
    experience_years: int = 0
    education: str | None = None
    role: str
    is_active: bool
    created_at: datetime | None = None

    model_config = {"from_attributes": True}


class UserUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    designation: str | None = None
    department: str | None = None
    job_role: str | None = None
    experience_years: int | None = Field(default=None, ge=0, le=50)
    education: str | None = None
