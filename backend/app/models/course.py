import enum
import uuid
from datetime import datetime

from pgvector.sqlalchemy import Vector
from sqlalchemy import Boolean, DateTime, Enum, Float, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def _enum_values(members):
    return [item.value for item in members]


class CourseProvider(str, enum.Enum):
    IGOT = "igot"
    NSSTA = "nssta"
    INTERNAL = "internal"


class CourseType(str, enum.Enum):
    COURSE = "course"
    TRAINING_PROGRAMME = "training_programme"
    LEARNING_RESOURCE = "learning_resource"


class CourseLevel(str, enum.Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class Course(Base):
    __tablename__ = "courses"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    external_id: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    title: Mapped[str] = mapped_column(String(300), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    provider: Mapped[CourseProvider] = mapped_column(
        Enum(CourseProvider, name="course_provider", values_callable=_enum_values),
        nullable=False,
        index=True,
    )
    course_type: Mapped[CourseType] = mapped_column(
        Enum(CourseType, name="course_type", values_callable=_enum_values),
        default=CourseType.COURSE,
        nullable=False,
    )
    level: Mapped[CourseLevel] = mapped_column(
        Enum(CourseLevel, name="course_level", values_callable=_enum_values),
        default=CourseLevel.BEGINNER,
        nullable=False,
    )
    duration_hours: Mapped[float | None] = mapped_column(Float, nullable=True)
    language: Mapped[str] = mapped_column(String(50), default="English", nullable=False)
    department: Mapped[str | None] = mapped_column(String(200), nullable=True)
    url: Mapped[str | None] = mapped_column(Text, nullable=True)
    thumbnail_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    embedding: Mapped[list[float] | None] = mapped_column(Vector(1024), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    competencies = relationship(
        "CourseCompetency", back_populates="course", cascade="all, delete-orphan"
    )
    enrollments = relationship(
        "CourseEnrollment", back_populates="course", cascade="all, delete-orphan"
    )
