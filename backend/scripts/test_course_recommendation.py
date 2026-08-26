import asyncio
import json

from app.core.database import AsyncSessionLocal
from app.services.course_recommendation_service import recommend_courses


async def main() -> None:
    user_profile = {
        "job_role": "Statistical Officer",
        "experience_years": 7,
        "skills": ["SQL", "Survey Design", "Data Collection"],
        "skill_gaps": ["Sampling", "Variance Estimation", "Data Quality", "Statistical Modeling"],
        "learning_objectives": [
            "Improve survey methodology",
            "Improve statistical analysis",
            "Improve data quality practices",
        ],
    }

    async with AsyncSessionLocal() as db:
        recommendations = await recommend_courses(
            db=db,
            user_profile=user_profile,
            limit_candidates=15,
            max_recommendations=5,
        )

    print(json.dumps(recommendations, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
