import sys
import tempfile
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.database import AsyncSessionLocal
from app.core.dependencies import get_current_user
from app.main import app
from app.models.user import User, UserRole


async def ensure_user() -> User:
    async with AsyncSessionLocal() as session:
        existing = await session.scalar(
            select(User).where(User.email == "stage7m-validation@example.com")
        )
        if existing:
            return existing

        user = User(
            id=uuid.uuid4(),
            email="stage7m-validation@example.com",
            password_hash="x",
            name="Stage7M Validator",
            designation="Analyst",
            department="Statistics",
            experience_years=2,
            education="B.Sc",
            role=UserRole.LEARNER,
            is_active=True,
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
        return user


async def main():
    user = await ensure_user()
    app.dependency_overrides[get_current_user] = lambda: user

    with tempfile.NamedTemporaryFile("wb", suffix=".txt", delete=False) as fh:
        fh.write(
            b"Sampling is the process of selecting a subset of observations from a population.\n"
            b"Simple random sampling gives each unit an equal chance of selection.\n"
        )
        temp_path = Path(fh.name)

    try:
        with temp_path.open("rb") as fh:
            resp = TestClient(app).post(
                "/api/v1/documents/upload",
                files={"file": ("sample.txt", fh.read(), "text/plain")},
            )
        print("STATUS", resp.status_code)
        print(resp.json())
    finally:
        try:
            temp_path.unlink(missing_ok=True)
        except Exception:
            pass


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
