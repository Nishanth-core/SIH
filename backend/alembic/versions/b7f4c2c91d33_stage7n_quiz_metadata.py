"""stage 7n quiz metadata

Revision ID: b7f4c2c91d33
Revises: a1f9d6c8e4a1
Create Date: 2026-08-26
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "b7f4c2c91d33"
down_revision: Union[str, Sequence[str], None] = "a1f9d6c8e4a1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    quizzes_columns = {col["name"] for col in inspector.get_columns("quizzes")}
    if "difficulty" not in quizzes_columns:
        op.add_column("quizzes", sa.Column("difficulty", sa.String(length=50), nullable=False, server_default="medium"))

    quiz_questions_columns = {col["name"] for col in inspector.get_columns("quiz_questions")}
    if "source_chunk_id" not in quiz_questions_columns:
        op.add_column("quiz_questions", sa.Column("source_chunk_id", sa.UUID(), nullable=True))
        op.create_index("ix_quiz_questions_source_chunk_id", "quiz_questions", ["source_chunk_id"])
        op.create_foreign_key(
            "fk_quiz_questions_source_chunk_id_document_chunks",
            "quiz_questions",
            "document_chunks",
            ["source_chunk_id"],
            ["id"],
            ondelete="SET NULL",
        )

    op.execute("UPDATE quizzes SET difficulty = 'medium' WHERE difficulty IS NULL")
    op.alter_column("quizzes", "difficulty", server_default=None)


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    quiz_questions_columns = {col["name"] for col in inspector.get_columns("quiz_questions")}
    if "source_chunk_id" in quiz_questions_columns:
        op.drop_constraint("fk_quiz_questions_source_chunk_id_document_chunks", "quiz_questions", type_="foreignkey")
        op.drop_index("ix_quiz_questions_source_chunk_id", table_name="quiz_questions")
        op.drop_column("quiz_questions", "source_chunk_id")

    quizzes_columns = {col["name"] for col in inspector.get_columns("quizzes")}
    if "difficulty" in quizzes_columns:
        op.drop_column("quizzes", "difficulty")
