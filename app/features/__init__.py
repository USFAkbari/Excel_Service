"""
Feature modules registry
"""
from fastapi import FastAPI
from .file_upload import router as upload_router
from .file_preview import router as preview_router
from .statistics import router as statistics_router
from .processing import router as processing_router
from .file_download import router as download_router


def register_features(app: FastAPI) -> None:
    """Register all feature routers"""
    app.include_router(upload_router, prefix="/api", tags=["file-upload"])
    app.include_router(preview_router, prefix="/api", tags=["preview"])
    app.include_router(statistics_router, prefix="/api", tags=["statistics"])
    app.include_router(processing_router, prefix="/api", tags=["processing"])
    app.include_router(download_router, prefix="/api", tags=["download"])

