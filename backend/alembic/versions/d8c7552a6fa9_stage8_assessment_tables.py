"""stage 8 assessment tables

Revision ID: d8c7552a6fa9
Revises: b7f4c2c91d33
Create Date: 2026-08-26
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "d8c7552a6fa9"
down_revision: Union[str, Sequence[str], None] = "b7f4c2c91d33"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    existing = set(inspector.get_table_names())

    if "assessments" not in existing:
        op.create_table(
            "assessments",
            sa.Column("id", sa.UUID(), nullable=False),
            sa.Column("user_id", sa.UUID(), nullable=False),
            sa.Column("document_id", sa.UUID(), nullable=True),
            sa.Column("title", sa.String(length=512), nullable=False, server_default="Generated Quiz"),
            sa.Column("questions", sa.JSON(), nullable=False, server_default=sa.text("'[]'::jsonb")),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
            sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
            sa.ForeignKeyConstraint(["document_id"], ["documents.id"], ondelete="SET NULL"),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index("ix_assessments_user_id", "assessments", ["user_id"])
        op.create_index("ix_assessments_document_id", "assessments", ["document_id"])

    if "assessment_attempts" not in existing:
        op.create_table(
            "assessment_attempts",
            sa.Column("id", sa.UUID(), nullable=False),
            sa.Column("assessment_id", sa.UUID(), nullable=False),
            sa.Column("user_id", sa.UUID(), nullable=False),
            sa.Column("answers", sa.JSON(), nullable=False, server_default=sa.text("'[]'::jsonb")),
            sa.Column("score", sa.Float(), nullable=False, server_default="0"),
            sa.Column("correct", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("incorrect", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("percentage", sa.Float(), nullable=False, server_default="0"),
            sa.Column("feedback", sa.String(length=4000), nullable=True),
            sa.Column("submitted_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
            sa.ForeignKeyConstraint(["assessment_id"], ["assessments.id"], ondelete="CASCADE"),
            sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index("ix_assessment_attempts_assessment_id", "assessment_attempts", ["assessment_id"])
        op.create_index("ix_assessment_attempts_user_id", "assessment_attempts", ["user_id"])


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    existing = set(inspector.get_table_names())

    if "assessment_attempts" in existing:
        op.drop_table("assessment_attempts")

    if "assessments" in existing:
        op.drop_table("assessments")
