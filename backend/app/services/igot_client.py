import os

import httpx


class IGOTClient:
    def __init__(self):
        self.base_url = os.getenv("IGOT_API_BASE_URL")
        self.api_key = os.getenv("IGOT_API_KEY")
        self.enabled = os.getenv("IGOT_SYNC_ENABLED", "false").lower() == "true"

    async def get_courses(self, page: int = 1, limit: int = 100):
        if not self.enabled:
            raise RuntimeError("iGOT integration is disabled")
        if not self.base_url:
            raise RuntimeError("IGOT_API_BASE_URL is not configured")

        headers = {}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        params = {"page": page, "limit": limit}
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(f"{self.base_url}/courses", headers=headers, params=params)
            response.raise_for_status()
            return response.json()
