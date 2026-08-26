"""stage 7a assessment foundation

Revision ID: a1f9d6c8e4a1
Revises: 3a4d6e4fe32b
Create Date: 2026-08-26
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "a1f9d6c8e4a1"
down_revision: Union[str, Sequence[str], None] = "3a4d6e4fe32b"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    existing = set(inspector.get_table_names())

    if "learning_materials" not in existing:
        op.create_table(
            "learning_materials",
            sa.Column("id", sa.UUID(), nullable=False),
            sa.Column("user_id", sa.UUID(), nullable=False),
            sa.Column("title", sa.String(length=512), nullable=False),
            sa.Column("filename", sa.String(length=512), nullable=True),
            sa.Column("file_type", sa.String(length=50), nullable=True),
            sa.Column("source_type", sa.String(length=50), nullable=False, server_default="upload"),
            sa.Column("storage_path", sa.String(length=1024), nullable=True),
            sa.Column("content_summary", sa.Text(), nullable=True),
            sa.Column("metadata", sa.JSON(), nullable=False, server_default=sa.text("'{}'::jsonb")),
            sa.Column("status", sa.String(length=50), nullable=False, server_default="uploaded"),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
            sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index("ix_learning_materials_user_id", "learning_materials", ["user_id"])

    if "quizzes" not in existing:
        op.create_table(
            "quizzes",
            sa.Column("id", sa.UUID(), nullable=False),
            sa.Column("user_id", sa.UUID(), nullable=False),
            sa.Column("learning_material_id", sa.UUID(), nullable=True),
            sa.Column("title", sa.String(length=512), nullable=False),
            sa.Column("description", sa.Text(), nullable=True),
            sa.Column("status", sa.String(length=50), nullable=False, server_default="draft"),
            sa.Column("question_count", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
            sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
            sa.ForeignKeyConstraint(["learning_material_id"], ["learning_materials.id"], ondelete="SET NULL"),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index("ix_quizzes_user_id", "quizzes", ["user_id"])
        op.create_index("ix_quizzes_learning_material_id", "quizzes", ["learning_material_id"])

    if "quiz_questions" not in existing:
        op.create_table(
            "quiz_questions",
            sa.Column("id", sa.UUID(), nullable=False),
            sa.Column("quiz_id", sa.UUID(), nullable=False),
            sa.Column("question", sa.Text(), nullable=False),
            sa.Column("options", sa.JSON(), nullable=False, server_default=sa.text("'[]'::jsonb")),
            sa.Column("correct_answer_index", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("explanation", sa.Text(), nullable=True),
            sa.Column("order_index", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
            sa.ForeignKeyConstraint(["quiz_id"], ["quizzes.id"], ondelete="CASCADE"),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index("ix_quiz_questions_quiz_id", "quiz_questions", ["quiz_id"])

    if "quiz_attempts" not in existing:
        op.create_table(
            "quiz_attempts",
            sa.Column("id", sa.UUID(), nullable=False),
            sa.Column("quiz_id", sa.UUID(), nullable=False),
            sa.Column("user_id", sa.UUID(), nullable=False),
            sa.Column("answers", sa.JSON(), nullable=False, server_default=sa.text("'[]'::jsonb")),
            sa.Column("score", sa.Float(), nullable=False, server_default="0"),
            sa.Column("total_questions", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("percentage", sa.Float(), nullable=False, server_default="0"),
            sa.Column("feedback", sa.Text(), nullable=True),
            sa.Column("passed", sa.Boolean(), nullable=False, server_default=sa.false()),
            sa.Column("submitted_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
            sa.ForeignKeyConstraint(["quiz_id"], ["quizzes.id"], ondelete="CASCADE"),
            sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index("ix_quiz_attempts_quiz_id", "quiz_attempts", ["quiz_id"])
        op.create_index("ix_quiz_attempts_user_id", "quiz_attempts", ["user_id"])

    if "documents" not in existing:
        op.create_table(
            "documents",
            sa.Column("id", sa.UUID(), nullable=False),
            sa.Column("user_id", sa.UUID(), nullable=False),
            sa.Column("filename", sa.String(length=512), nullable=False),
            sa.Column("file_type", sa.String(length=32), nullable=False),
            sa.Column("storage_path", sa.String(length=1024), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
            sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index("ix_documents_user_id", "documents", ["user_id"])

    if "document_chunks" not in existing:
        op.create_table(
            "document_chunks",
            sa.Column("id", sa.UUID(), nullable=False),
            sa.Column("document_id", sa.UUID(), nullable=False),
            sa.Column("content", sa.Text(), nullable=False),
            sa.Column("embedding", sa.JSON(), nullable=True),
            sa.Column("page_number", sa.Integer(), nullable=False, server_default="1"),
            sa.Column("extra", sa.JSON(), nullable=False, server_default=sa.text("'{}'::jsonb")),
            sa.ForeignKeyConstraint(["document_id"], ["documents.id"], ondelete="CASCADE"),
            sa.PrimaryKeyConstraint("id"),
        )


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    existing = set(inspector.get_table_names())

    for table_name in ["document_chunks", "documents", "quiz_attempts", "quiz_questions", "quizzes", "learning_materials"]:
        if table_name in existing:
            op.drop_table(table_name)
