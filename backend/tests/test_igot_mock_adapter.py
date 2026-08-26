from app.services.igot_mock_adapter import fetch_mock_igot_courses


def test_mock_igot_adapter_returns_courses():
    data = fetch_mock_igot_courses()
    assert "courses" in data
    assert len(data["courses"]) >= 3
    assert data["courses"][0]["title"]
