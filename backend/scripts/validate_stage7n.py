import asyncio
import sys
import tempfile
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from httpx import ASGITransport, AsyncClient
from sqlalchemy import select

from app.core.database import AsyncSessionLocal
from app.core.dependencies import get_current_user
from app.main import app
from app.models.user import User, UserRole


async def ensure_user() -> User:
    async with AsyncSessionLocal() as session:
        existing = await session.scalar(select(User).where(User.email == "stage7n_validation@example.com"))
        if existing:
            return existing

        user = User(
            id=uuid.uuid4(),
            email="stage7n_validation@example.com",
            password_hash="x",
            name="Stage7N Validator",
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
    temp_path = None
    try:
        content = (
            b"Sampling is the process of selecting a subset of observations from a population.\n"
            b"Simple random sampling gives each unit an equal chance of selection.\n"
            b"Stratified sampling divides a population into groups called strata before sampling.\n"
        )
        with tempfile.NamedTemporaryFile("wb", suffix=".txt", delete=False) as fh:
            fh.write(content)
            temp_path = Path(fh.name)

        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as client:
            with temp_path.open("rb") as fh:
                upload = await client.post(
                    "/api/v1/documents/upload",
                    files={"file": ("sample.txt", fh.read(), "text/plain")},
                )
            print("UPLOAD", upload.status_code)
            print(upload.json())
            if upload.status_code != 200:
                raise SystemExit(1)

            document_id = upload.json()["id"]
            resp = await client.post(
                "/api/v1/assessments/quizzes/generate",
                json={"document_id": str(document_id), "question_count": 2, "difficulty": "medium"},
            )
            print("QUIZ", resp.status_code)
            print(resp.json())
            if resp.status_code != 200:
                raise SystemExit(1)
    finally:
        app.dependency_overrides.clear()
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


if __name__ == "__main__":
    asyncio.run(main())
