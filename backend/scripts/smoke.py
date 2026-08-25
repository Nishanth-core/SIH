import json
import urllib.request

base = "http://127.0.0.1:8000"


def req(method, path, data=None, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    body = None if data is None else json.dumps(data).encode()
    r = urllib.request.Request(base + path, data=body, headers=headers, method=method)
    with urllib.request.urlopen(r) as resp:
        return json.loads(resp.read().decode())


print("health", req("GET", "/health"))
tok = req("POST", "/auth/login", {"email": "arjun.sharma@example.com", "password": "password123"})["access_token"]
print("token_ok", bool(tok))
me = req("GET", "/api/users/me", token=tok)
print("me", me["name"], me["designation"])
gaps = req("GET", "/api/competencies/gaps", token=tok)
print("overall", gaps["overall_competency"])
print("top_gaps", [(g["competency"], g["gap"], g["priority"]) for g in gaps["skill_gaps"][:5]])
recs = req("GET", "/api/recommendations", token=tok)
print("recs", [(r["course"]["title"][:60], r["matched_gaps"]) for r in recs[:4]])
dash = req("GET", "/api/analytics/dashboard", token=tok)
print("dash_metrics", dash["metrics"])
iv = req(
    "POST",
    "/interview/start",
    {"topic": "Sampling", "difficulty": "Adaptive", "type": "Conceptual Assessment", "duration_minutes": 10},
    token=tok,
)
print("interview_id", iv["interview_id"])
ans = req(
    "POST",
    f"/api/interviews/{iv['interview_id']}/answer",
    {
        "answer": "Stratified sampling divides the population into homogeneous strata and samples from each to improve representation of subgroups in official household surveys like NSS."
    },
    token=tok,
)
print("answer_score", ans.get("entry", {}).get("score"), ans.get("status"))
