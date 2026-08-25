"""Apply remaining work: seed framework if tables exist, then demo assess."""
import asyncio
import json
import uuid
import urllib.error
import urllib.request

from app.core.database import AsyncSessionLocal
from app.services.seed import seed_competency_framework


async def seed():
    async with AsyncSessionLocal() as session:
        await seed_competency_framework(session)
        print("seed_ok")


def req(method, path, data=None, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    body = None if data is None else json.dumps(data).encode()
    r = urllib.request.Request("http://127.0.0.1:8000" + path, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(r, timeout=30) as resp:
            return resp.status, json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read().decode())


asyncio.run(seed())

status, roles = req("GET", "/api/v1/roles")
print("roles", status, len(roles) if isinstance(roles, list) else roles)

status, fw = req("GET", "/api/v1/competencies/framework")
print("framework", status, list((fw.get("domains") or {}).keys()) if isinstance(fw, dict) else fw)

email = f"gap.{uuid.uuid4().hex[:8]}@test.com"
status, auth = req(
    "POST",
    "/api/v1/auth/register",
    {
        "email": email,
        "password": "Test@123456",
        "name": "Gap Tester",
        "designation": "Statistical Officer",
        "department": "NSO",
        "experience_years": 6,
    },
)
print("register", status)
token = auth["tokens"]["access_token"]
status, gaps = req(
    "POST",
    "/api/v1/competencies/assess",
    {
        "job_role": "Statistical Officer",
        "skills": {"Python": 2, "SQL": 3, "Sampling": 4, "AI/ML": 1, "Survey Design": 3, "Ethics": 4},
    },
    token=token,
)
print("assess", status, "overall", gaps.get("overall_competency") if isinstance(gaps, dict) else gaps)
if isinstance(gaps, dict):
    top = [(g["competency"], g["gap"], g["priority"]) for g in gaps.get("skill_gaps", [])[:5]]
    print("top_gaps", top)
