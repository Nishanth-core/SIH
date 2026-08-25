import asyncio
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.core.database import AsyncSessionLocal
from app.services.seed import seed_competency_framework, seed_course_catalogue


async def main() -> None:
    async with AsyncSessionLocal() as db:
        await seed_competency_framework(db)
        await seed_course_catalogue(db)
    print("Course catalogue seeded successfully.")


if __name__ == "__main__":
    asyncio.run(main())
