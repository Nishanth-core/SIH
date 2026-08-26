import asyncio

import pytest

from app.services.igot_client import IGOTClient
from app.services.igot_mapper import normalize_igot_course


def test_igot_client_disabled_raises_runtime_error():
    client = IGOTClient()
    with pytest.raises(RuntimeError, match="disabled"):
        asyncio.run(client.get_courses())


def test_normalize_igot_course_maps_fields():
    course = normalize_igot_course({
        "id": "abc-123",
        "title": "Data Governance",
        "description": "Master data governance basics",
        "language": "English",
        "difficulty": "intermediate",
        "url": "https://example.com/course",
        "duration_hours": 6,
    })

    assert course.external_id == "abc-123"
    assert course.title == "Data Governance"
    assert course.provider == "iGOT Karmayogi"
    assert course.language == "English"
    assert course.difficulty == "intermediate"
    assert course.url == "https://example.com/course"
    assert course.duration_hours == 6
