from datetime import datetime

from pydantic import BaseModel


class DocumentPublic(BaseModel):
    id: str
    filename: str
    file_type: str
    created_at: datetime | None = None
    chunk_count: int = 0

    model_config = {"from_attributes": True}


class RagQuery(BaseModel):
    query: str
    document_id: str | None = None
    top_k: int = 5


class RagAnswer(BaseModel):
    answer: str
    sources: list[dict]
