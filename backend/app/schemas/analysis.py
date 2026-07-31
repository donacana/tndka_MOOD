from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ImageMetrics(BaseModel):
    brightness: float = Field(ge=0, le=100)
    saturation: float = Field(ge=0, le=100)
    warmth: float = Field(ge=-100, le=100)
    spatiality: str


class WorkMatch(BaseModel):
    title: str
    category: str
    reason: str
    source_note: str


class MusicRecommendation(BaseModel):
    title: str
    artist: str
    reason: str
    search_query: str


class AnalysisResult(BaseModel):
    mode: str
    keywords: list[str]
    objects: list[str]
    moods: list[str]
    metrics: ImageMetrics
    work: WorkMatch
    curated_line: str
    music: list[MusicRecommendation]


class Base64AnalysisRequest(BaseModel):
    filename: str = "uploaded-image.jpg"
    mime_type: str = "image/jpeg"
    image_base64: str


class AnalysisResponse(BaseModel):
    id: int
    original_filename: str
    image_url: str
    analysis_mode: str
    result: AnalysisResult
    created_at: datetime


class AnalysisListItem(BaseModel):
    id: int
    original_filename: str
    image_url: str
    analysis_mode: str
    matched_work_title: str
    moods: list[str]
    curated_line: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DeleteResponse(BaseModel):
    message: str
    deleted_id: int


class ErrorDetail(BaseModel):
    detail: str
    context: dict[str, Any] | None = None
