"""
File upload feature models
"""
from pydantic import BaseModel
from typing import Optional


class UploadResponse(BaseModel):
    """Response model for file upload"""
    success: bool
    file_ids: list[str]
    columns: list[str]
    detected_columns: dict[str, Optional[str]]
    message: str


class ExclusionUploadResponse(BaseModel):
    """Response model for exclusion file upload"""
    success: bool
    file_id: str
    columns: list[str]
    detected_mobile_column: Optional[str]
    message: str

