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


def main() -> None:
    status, courses = req("GET", "/api/v1/courses")
    print("list_courses", status, len(courses) if isinstance(courses, list) else courses)
    if status != 200 or not courses:
        raise SystemExit("GET /courses failed")

    python = next(c for c in courses if c["title"] == "Python for Data Analysis")
    course_id = python["id"]
    status, detail = req("GET", f"/api/v1/courses/{course_id}")
    print("get_course", status, detail.get("title"), "mappings", len(detail.get("competencies") or []))

    email = f"course.{uuid.uuid4().hex[:8]}@test.com"
    status, auth = req(
        "POST",
        "/api/v1/auth/register",
        {
            "email": email,
            "password": "Test@123456",
            "name": "Course Tester",
            "designation": "Statistical Officer",
            "department": "NSO",
            "experience_years": 4,
        },
    )
    print("register", status)
    if status != 201:
        raise SystemExit(auth)
    token = auth["tokens"]["access_token"]

    status, comps = req("GET", "/api/v1/competencies")
    stats = next(c for c in comps if c["name"] == "Statistics")
    status, mapped = req(
        "POST",
        f"/api/v1/courses/{course_id}/competencies",
        {"competency_id": stats["id"], "target_level": 3, "relevance_score": 0.5},
        token=token,
    )
    print("map_competency", status, mapped)

    status, enrolled = req("POST", "/api/v1/enrollments", {"course_id": course_id}, token=token)
    print("enroll", status, enrolled)
    if status != 200:
        raise SystemExit(enrolled)
    enrollment_id = enrolled["id"]

    status, history = req("GET", "/api/v1/enrollments/me", token=token)
    print("history", status, history[0]["status"] if history else history)

    status, updated = req(
        "PATCH",
        f"/api/v1/enrollments/{enrollment_id}",
        {"status": "in_progress", "progress_percent": 45, "learning_hours": 4.5},
        token=token,
    )
    print("progress", status, updated)

    status, history = req("GET", "/api/v1/enrollments/me", token=token)
    row = history[0]
    print("history_after", row["status"], row["progress_percent"], row["learning_hours"])

    status, done = req(
        "PATCH",
        f"/api/v1/enrollments/{enrollment_id}",
        {"status": "completed"},
        token=token,
    )
    print("complete", status, done.get("status"), done.get("progress_percent"))
    if done.get("progress_percent") != 100:
        raise SystemExit("completed enrollment did not set progress to 100")
    print("stage 4 http checks passed")


if __name__ == "__main__":
    main()
