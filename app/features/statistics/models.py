"""
Statistics feature models
"""
from pydantic import BaseModel
from typing import Optional, Any


class StatisticsRequest(BaseModel):
    """Request model for statistics"""
    file_ids: list[str]
    columns: Optional[list[str]] = None


class StatisticsResponse(BaseModel):
    """Response model for statistics"""
    success: bool
    statistics: dict[str, Any]

