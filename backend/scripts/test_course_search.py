import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.core.database import AsyncSessionLocal
from app.services.course_search_service import search_courses


async def main() -> None:
    query = """
    I am a statistical officer who needs to improve sampling methods,
    survey design and variance estimation.
    """

    async with AsyncSessionLocal() as db:
        results = await search_courses(db=db, query=query, limit=10)
        print(f"\nFound {len(results)} courses\n")

        for rank, (course, distance) in enumerate(results, start=1):
            similarity = 1 - float(distance)
            print(f"{rank}. [{course.external_id or course.id}] {course.title}")
            print(f"   Domain: {course.department or 'General'}")
            print(f"   Similarity: {similarity:.4f}")
            print(f"   URL: {course.url}")
            print()


if __name__ == "__main__":
    asyncio.run(main())
