from __future__ import annotations

from pydantic import BaseModel


class VectorSearchRequest(BaseModel):
    session_id: str
    query: str
    top_k: int = 5


class VectorSearchResult(BaseModel):
    id: str
    document: str
    metadata: dict
    score: float | None = None


class VectorSearchResponse(BaseModel):
    session_id: str
    results: list[VectorSearchResult]
