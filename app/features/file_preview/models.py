"""
File preview feature models
"""
from pydantic import BaseModel
from typing import Any


class PreviewRequest(BaseModel):
    """Request model for preview"""
    file_ids: list[str]
    rows: int = 10


class PreviewResponse(BaseModel):
    """Response model for preview"""
    success: bool
    preview: list[dict[str, Any]]
    columns: list[str]
    total_rows: int
    preview_rows: int

