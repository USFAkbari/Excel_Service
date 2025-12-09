"""
File upload API routes
"""
from fastapi import APIRouter, UploadFile, File, Depends
from typing import List
from app.shared.storage import get_storage_manager, StorageManager
from app.features.file_upload.service import FileUploadService
from app.features.file_upload.models import UploadResponse, ExclusionUploadResponse
from app.shared.responses import success_response, error_response


router = APIRouter()


def get_upload_service(
    storage_manager: StorageManager = Depends(get_storage_manager)
) -> FileUploadService:
    """Dependency to get upload service"""
    return FileUploadService(storage_manager)


@router.post("/upload", response_model=UploadResponse)
async def upload_files(
    files: List[UploadFile] = File(...),
    service: FileUploadService = Depends(get_upload_service)
):
    """Handle file upload and return column information"""
    try:
        result = await service.upload_files(files)
        return UploadResponse(**result)
    except ValueError as e:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail=f"خطا در آپلود: {str(e)}")


@router.post("/upload-exclusion", response_model=ExclusionUploadResponse)
async def upload_exclusion_file(
    file: UploadFile = File(...),
    service: FileUploadService = Depends(get_upload_service)
):
    """Handle exclusion file upload for mobile number exclusion"""
    try:
        result = await service.upload_exclusion_file(file)
        return ExclusionUploadResponse(**result)
    except ValueError as e:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail=f"خطا در آپلود: {str(e)}")

