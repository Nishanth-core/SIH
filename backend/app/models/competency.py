import uuid

from sqlalchemy import ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Competency(Base):
    __tablename__ = "competencies"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    domain: Mapped[str] = mapped_column(String(128), index=True)
    description: Mapped[str] = mapped_column(Text, default="")


class UserCompetency(Base):
    __tablename__ = "user_competencies"
    __table_args__ = (UniqueConstraint("user_id", "competency_id", name="uq_user_competency"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    competency_id: Mapped[str] = mapped_column(ForeignKey("competencies.id", ondelete="CASCADE"))
    current_level: Mapped[int] = mapped_column(Integer, default=1)
    target_level: Mapped[int] = mapped_column(Integer, default=3)
    gap: Mapped[int] = mapped_column(Integer, default=0)

    user = relationship("User", back_populates="competencies")
    competency = relationship("Competency")


class RoleTarget(Base):
    __tablename__ = "role_targets"
    __table_args__ = (UniqueConstraint("role_name", "competency_id", name="uq_role_competency"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    role_name: Mapped[str] = mapped_column(String(255), index=True)
    competency_id: Mapped[str] = mapped_column(ForeignKey("competencies.id", ondelete="CASCADE"))
    target_level: Mapped[int] = mapped_column(Integer, default=3)

    competency = relationship("Competency")
