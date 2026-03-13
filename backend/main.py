from __future__ import annotations

from typing import List, Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .search import search_details


class SearchRequest(BaseModel):
    query: Optional[str] = None
    host_element: Optional[str] = None
    adjacent_element: Optional[str] = None
    exposure: Optional[str] = None


class SearchResult(BaseModel):
    detail_id: int
    title: str
    score: int
    explanation: str


class SearchResponse(BaseModel):
    results: List[SearchResult]


app = FastAPI(title="PiAxis Architectural Detail Search API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["POST", "OPTIONS"],
    allow_headers=["*"],
)


@app.post("/search", response_model=SearchResponse)
def search(request: SearchRequest) -> SearchResponse:
    # Normalize empty strings to None
    query = request.query or None
    host_element = request.host_element or None
    adjacent_element = request.adjacent_element or None
    exposure = request.exposure or None

    raw_results = search_details(
        query=query,
        host_element=host_element,
        adjacent_element=adjacent_element,
        exposure=exposure,
    )
    return SearchResponse(results=[SearchResult(**item) for item in raw_results])

