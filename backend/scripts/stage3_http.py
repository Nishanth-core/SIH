import json
import uuid
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:8000"


def req(method, path, data=None, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    body = None if data is None else json.dumps(data).encode()
    request = urllib.request.Request(BASE + path, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=45) as resp:
            return resp.status, json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode()
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            parsed = {"raw": raw}
        return exc.code, parsed


status, roles = req("GET", "/api/v1/roles")
print("roles", status, [r.get("name") for r in roles] if isinstance(roles, list) else roles)

status, fw = req("GET", "/api/v1/competencies/framework")
print("framework", status, list((fw or {}).get("domains", {}).keys()))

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
if status != 201:
    raise SystemExit(auth)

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
    print("job_role", gaps.get("job_role"))
    print("top_gaps", [(g["competency"], g["gap"], g["priority"]) for g in gaps.get("skill_gaps", [])[:6]])
