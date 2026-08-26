import os

from app.services.igot_client import IGOTClient
from app.services.igot_mock_client import IGOTMockClient


def get_igot_client():
    mode = os.getenv("IGOT_MODE", "mock").lower()
    if mode == "real":
        return IGOTClient()
    return IGOTMockClient()
