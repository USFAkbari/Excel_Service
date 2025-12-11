"""
File download API routes
"""
from fastapi import APIRouter, Depends, HTTPException
from app.shared.storage import get_storage_manager, StorageManager
from app.features.file_download.service import FileDownloadService


router = APIRouter()


def get_download_service(
    storage_manager: StorageManager = Depends(get_storage_manager)
) -> FileDownloadService:
    """Dependency to get download service"""
    return FileDownloadService(storage_manager)


@router.get("/download/{filename}")
async def download_file(
    filename: str,
    service: FileDownloadService = Depends(get_download_service)
):
    """
    Download processed file
    
    Note: File will be automatically deleted 5 seconds after download starts
    """
    try:
        return service.get_file_response(filename)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"خطا در دانلود: {str(e)}")

