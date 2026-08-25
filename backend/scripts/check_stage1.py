import json
import urllib.request

base = "http://127.0.0.1:8000"
for path in ["/api/v1", "/api/v1/", "/api/v1/db"]:
    with urllib.request.urlopen(base + path) as resp:
        print(path, resp.status, json.loads(resp.read().decode()))
