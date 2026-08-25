from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_api_root():
    response = client.get("/api/v1")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "running"
    assert body["version"] == "1.0.0"


def test_health_check():
    response = client.get("/api/v1/")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "healthy"
    assert "SIH" in body["service"]
