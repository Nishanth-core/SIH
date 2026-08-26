import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlalchemy import text

from app.core.database import engine


async def main():
    async with engine.begin() as conn:
        await conn.execute(
            text("ALTER TABLE quizzes ADD COLUMN IF NOT EXISTS difficulty VARCHAR(50) NOT NULL DEFAULT 'medium'")
        )
        await conn.execute(
            text("ALTER TABLE quiz_questions ADD COLUMN IF NOT EXISTS source_chunk_id UUID NULL")
        )
        await conn.execute(
            text("CREATE INDEX IF NOT EXISTS ix_quiz_questions_source_chunk_id ON quiz_questions (source_chunk_id)")
        )

        exists = await conn.scalar(
            text(
                "SELECT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'fk_quiz_questions_source_chunk_id_document_chunks')"
            )
        )
        if not exists:
            await conn.execute(
                text(
                    "ALTER TABLE quiz_questions ADD CONSTRAINT fk_quiz_questions_source_chunk_id_document_chunks "
                    "FOREIGN KEY (source_chunk_id) REFERENCES document_chunks(id) ON DELETE SET NULL"
                )
            )

        print("SCHEMA_OK")


if __name__ == "__main__":
    asyncio.run(main())
