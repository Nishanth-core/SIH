import asyncio
from sqlalchemy import text
from app.core.database import AsyncSessionLocal

async def main():
    async with AsyncSessionLocal() as db:
        ver = (await db.execute(text("select version_num from alembic_version"))).scalar()
        print("alembic_version", ver)
        tables = (await db.execute(text(
            "select tablename from pg_tables where schemaname='public' order by 1"
        ))).scalars().all()
        print("tables", tables)

asyncio.run(main())
