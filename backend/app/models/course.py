import uuid

from sqlalchemy import JSON, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Course(Base):
    __tablename__ = "courses"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    external_id: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(512))
    description: Mapped[str] = mapped_column(Text, default="")
    provider: Mapped[str] = mapped_column(String(255), default="iGOT Karmayogi")
    url: Mapped[str] = mapped_column(String(1024), default="https://igotkarmayogi.gov.in/")
    difficulty: Mapped[str] = mapped_column(String(64), default="Intermediate")
    duration_hours: Mapped[float] = mapped_column(Float, default=4.0)
    category: Mapped[str] = mapped_column(String(128), default="Official Statistics")
    tags: Mapped[list] = mapped_column(JSON, default=list)
    embedding: Mapped[list | None] = mapped_column(JSON, nullable=True)

    competencies = relationship("CourseCompetency", back_populates="course", cascade="all, delete-orphan")


class CourseCompetency(Base):
    __tablename__ = "course_competencies"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    course_id: Mapped[str] = mapped_column(ForeignKey("courses.id", ondelete="CASCADE"))
    competency_id: Mapped[str] = mapped_column(ForeignKey("competencies.id", ondelete="CASCADE"))
    weight: Mapped[int] = mapped_column(Integer, default=1)

    course = relationship("Course", back_populates="competencies")
    competency = relationship("Competency")
