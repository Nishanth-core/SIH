def fetch_mock_igot_courses() -> dict:
    return {
        "courses": [
            {
                "id": "MOCK-IGOT-001",
                "title": "Data Governance Fundamentals",
                "description": "Understand governance frameworks, stewardship, and data quality in public-sector settings.",
                "language": "English",
                "difficulty": "beginner",
                "url": "https://example.com/mock/igot/data-governance",
                "duration_hours": 6,
            },
            {
                "id": "MOCK-IGOT-002",
                "title": "Python for Public Data Analysis",
                "description": "Build practical Python skills for data cleaning, analysis, and reporting in government workflows.",
                "language": "English",
                "difficulty": "intermediate",
                "url": "https://example.com/mock/igot/python-public-data",
                "duration_hours": 12,
            },
            {
                "id": "MOCK-IGOT-003",
                "title": "Survey Methods and Sampling",
                "description": "Learn survey design, sampling methods, and quality checks for official statistics.",
                "language": "English",
                "difficulty": "advanced",
                "url": "https://example.com/mock/igot/survey-methods",
                "duration_hours": 16,
            },
        ]
    }
