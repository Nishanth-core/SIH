import json
import urllib.error
import urllib.request
import uuid

base = "http://127.0.0.1:8000"


def req(method, path, data=None, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    body = None if data is None else json.dumps(data).encode()
    r = urllib.request.Request(base + path, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(r) as resp:
            return resp.status, json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read().decode())


email = f"nishanth.{uuid.uuid4().hex[:8]}@test.com"
payload = {
    "email": email,
    "password": "Test@123456",
    "name": "Nishanth",
    "designation": "Statistical Officer",
    "department": "Department of Statistics",
    "experience_years": 5,
    "education": "B.Tech",
}
status, body = req("POST", "/api/v1/auth/register", payload)
print("register", status, body.get("user", {}).get("email"), list(body.get("tokens", {}).keys()))
access = body["tokens"]["access_token"]
refresh = body["tokens"]["refresh_token"]
status, me = req("GET", "/api/v1/users/me", token=access)
print("me", status, me.get("name"), me.get("role"))
status, rotated = req("POST", "/api/v1/auth/refresh", {"refresh_token": refresh})
print("refresh", status, list(rotated.keys()) if isinstance(rotated, dict) else rotated)
status, login = req("POST", "/api/v1/auth/login", {"email": email, "password": "Test@123456"})
print("login", status, login.get("user", {}).get("email"))
