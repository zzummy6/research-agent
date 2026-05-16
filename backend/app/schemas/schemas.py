from datetime import datetime
from typing import Optional, Any
from pydantic import BaseModel, Field


class SearchResult(BaseModel):
    url: str
    title: str
    snippet: str


class CleanPage(BaseModel):
    url: str
    title: str
    content: str
    author: Optional[str] = None
    publish_date: Optional[str] = None


class DocumentChunk(BaseModel):
    text: str
    metadata: dict = Field(default_factory=dict)


class VectorIndexResult(BaseModel):
    index_id: str
    chunk_count: int


class Evidence(BaseModel):
    content: str
    source_url: str
    source_title: str
    score: float


class ExportResult(BaseModel):
    file_path: str
    format: str


class ResearchStartRequest(BaseModel):
    topic: str = Field(..., min_length=1, max_length=500)
    requirements: Optional[str] = None


class ChapterRerunRequest(BaseModel):
    section_id: int


class TaskStatusResponse(BaseModel):
    id: int
    topic: str
    status: str
    created_at: datetime
    updated_at: datetime


class SectionResponse(BaseModel):
    id: int
    title: str
    content: str
    order_index: int
    status: str
    sources: list[dict]


class SourceResponse(BaseModel):
    id: int
    url: str
    title: Optional[str]
    created_at: datetime


class StreamEvent(BaseModel):
    event: str
    data: dict


class ChapterOutline(BaseModel):
    title: str
    description: str
    keywords: list[str]


class PlanResponse(BaseModel):
    outline: list[ChapterOutline]
    search_queries: list[str]
