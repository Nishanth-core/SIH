"""add course recommendations

Revision ID: 0006_recommendations
Revises: 0005_courses
Create Date: 2026-08-26
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0006_recommendations"
down_revision: Union[str, Sequence[str], None] = "0005_courses"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "course_recommendations",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("course_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("competency_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("match_score", sa.Float(), nullable=False),
        sa.Column("priority", sa.String(length=20), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False, server_default="recommended"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["course_id"], ["courses.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["competency_id"], ["competencies.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_course_recommendations_user_id", "course_recommendations", ["user_id"])
    op.create_index("ix_course_recommendations_course_id", "course_recommendations", ["course_id"])
    op.create_index("ix_course_recommendations_competency_id", "course_recommendations", ["competency_id"])


def downgrade() -> None:
    op.drop_index("ix_course_recommendations_competency_id", table_name="course_recommendations")
    op.drop_index("ix_course_recommendations_course_id", table_name="course_recommendations")
    op.drop_index("ix_course_recommendations_user_id", table_name="course_recommendations")
    op.drop_table("course_recommendations")
