import asyncio
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from httpx import ASGITransport, AsyncClient

from app.main import app


async def main():
    email = f"stage7m_{uuid.uuid4().hex[:8]}@example.com"
    payload = {
        "email": email,
        "password": "Password123!",
        "name": "Stage7M Validator",
        "designation": "Analyst",
        "department": "Statistics",
        "experience_years": 2,
        "education": "B.Sc",
    }

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as client:
        reg = await client.post("/api/v1/auth/register", json=payload)
        print("REGISTER", reg.status_code)
        print(reg.json())
        if reg.status_code != 201:
            raise SystemExit(1)

        token = reg.json()["tokens"]["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        file_bytes = b"Sampling is the process of selecting a subset of observations from a population.\nSimple random sampling gives each unit an equal chance of selection.\n"
        files = {"file": ("sample.txt", file_bytes, "text/plain")}
        upload = await client.post("/api/v1/documents/upload", files=files, headers=headers)
        print("UPLOAD", upload.status_code)
        print(upload.json())
        if upload.status_code != 200:
            raise SystemExit(1)

        doc_id = upload.json()["id"]
        list_resp = await client.get("/api/v1/documents", headers=headers)
        print("LIST", list_resp.status_code)
        print(list_resp.json())

        if list_resp.status_code == 200:
            items = list_resp.json()
            match = next((d for d in items if d["id"] == doc_id), None)
            if match:
                print("CHUNKS", match.get("chunk_count"))


if __name__ == "__main__":
    asyncio.run(main())
