"""add course catalogue, competency mappings, and enrollments

Revision ID: 0005_courses
Revises: 0004_competencies
Create Date: 2026-08-26
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0005_courses"
down_revision: Union[str, Sequence[str], None] = "0004_competencies"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    course_provider = postgresql.ENUM("igot", "nssta", "internal", name="course_provider", create_type=False)
    course_type = postgresql.ENUM("course", "training_programme", "learning_resource", name="course_type", create_type=False)
    course_level = postgresql.ENUM("beginner", "intermediate", "advanced", name="course_level", create_type=False)
    enrollment_status = postgresql.ENUM(
        "enrolled", "in_progress", "completed", "dropped", name="enrollment_status", create_type=False
    )
    bind = op.get_bind()
    course_provider.create(bind, checkfirst=True)
    course_type.create(bind, checkfirst=True)
    course_level.create(bind, checkfirst=True)
    enrollment_status.create(bind, checkfirst=True)

    op.create_table(
        "courses",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("external_id", sa.String(length=255), nullable=True),
        sa.Column("title", sa.String(length=300), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("provider", postgresql.ENUM(name="course_provider", create_type=False), nullable=False),
        sa.Column("course_type", postgresql.ENUM(name="course_type", create_type=False), nullable=False),
        sa.Column("level", postgresql.ENUM(name="course_level", create_type=False), nullable=False),
        sa.Column("duration_hours", sa.Float(), nullable=True),
        sa.Column("language", sa.String(length=50), nullable=False, server_default="English"),
        sa.Column("department", sa.String(length=200), nullable=True),
        sa.Column("url", sa.Text(), nullable=True),
        sa.Column("thumbnail_url", sa.Text(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_courses_external_id", "courses", ["external_id"])
    op.create_index("ix_courses_title", "courses", ["title"])
    op.create_index("ix_courses_provider", "courses", ["provider"])
    op.create_index("ix_courses_is_active", "courses", ["is_active"])

    op.create_table(
        "course_competencies",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("course_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("competency_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("target_level", sa.Integer(), nullable=False),
        sa.Column("relevance_score", sa.Float(), nullable=False, server_default="1"),
        sa.ForeignKeyConstraint(["course_id"], ["courses.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["competency_id"], ["competencies.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("course_id", "competency_id", name="uq_course_competency"),
    )
    op.create_index("ix_course_competencies_course_id", "course_competencies", ["course_id"])
    op.create_index("ix_course_competencies_competency_id", "course_competencies", ["competency_id"])

    op.create_table(
        "course_enrollments",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("course_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("status", postgresql.ENUM(name="enrollment_status", create_type=False), nullable=False),
        sa.Column("progress_percent", sa.Float(), nullable=False, server_default="0"),
        sa.Column("learning_hours", sa.Float(), nullable=False, server_default="0"),
        sa.Column("enrolled_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["course_id"], ["courses.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "course_id", name="uq_user_course_enrollment"),
    )
    op.create_index("ix_course_enrollments_user_id", "course_enrollments", ["user_id"])
    op.create_index("ix_course_enrollments_course_id", "course_enrollments", ["course_id"])


def downgrade() -> None:
    op.drop_index("ix_course_enrollments_course_id", table_name="course_enrollments")
    op.drop_index("ix_course_enrollments_user_id", table_name="course_enrollments")
    op.drop_table("course_enrollments")
    op.drop_index("ix_course_competencies_competency_id", table_name="course_competencies")
    op.drop_index("ix_course_competencies_course_id", table_name="course_competencies")
    op.drop_table("course_competencies")
    op.drop_index("ix_courses_is_active", table_name="courses")
    op.drop_index("ix_courses_provider", table_name="courses")
    op.drop_index("ix_courses_title", table_name="courses")
    op.drop_index("ix_courses_external_id", table_name="courses")
    op.drop_table("courses")
    postgresql.ENUM(name="enrollment_status").drop(op.get_bind(), checkfirst=True)
    postgresql.ENUM(name="course_level").drop(op.get_bind(), checkfirst=True)
    postgresql.ENUM(name="course_type").drop(op.get_bind(), checkfirst=True)
    postgresql.ENUM(name="course_provider").drop(op.get_bind(), checkfirst=True)
