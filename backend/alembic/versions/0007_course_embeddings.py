"""add course embeddings

Revision ID: 0007_course_embeddings
Revises: 0006_recommendations
Create Date: 2026-08-26
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from pgvector.sqlalchemy import Vector

revision: str = "0007_course_embeddings"
down_revision: Union[str, Sequence[str], None] = "0006_recommendations"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("courses", sa.Column("embedding", Vector(1024), nullable=True))


def downgrade() -> None:
    op.drop_column("courses", "embedding")
