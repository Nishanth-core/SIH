import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import func, select

from app.core.database import AsyncSessionLocal
from app.models.course import Course
from app.services.seed import import_course_dataset_csv


async def main() -> None:
    root = Path(__file__).resolve().parents[1]
    dataset_path = (root.parent / "dataset" / "sih_total_karmayogi_dataset_updated.csv.xls").resolve()

    async with AsyncSessionLocal() as db:
        imported = await import_course_dataset_csv(db, dataset_path)
        count = await db.scalar(select(func.count()).select_from(Course))
        print(f"imported={imported}")
        print(f"course_count={count}")


if __name__ == "__main__":
    asyncio.run(main())
