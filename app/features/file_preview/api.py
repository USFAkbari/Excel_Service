"""
File preview API routes
"""
from fastapi import APIRouter, Depends
from app.shared.storage import get_storage_manager, StorageManager
from app.features.file_preview.service import FilePreviewService
from app.features.file_preview.models import PreviewRequest, PreviewResponse
from app.shared.responses import success_response, error_response


router = APIRouter()


def get_preview_service(
    storage_manager: StorageManager = Depends(get_storage_manager)
) -> FilePreviewService:
    """Dependency to get preview service"""
    return FilePreviewService(storage_manager)


@router.post("/preview", response_model=PreviewResponse)
async def preview_data(
    request: PreviewRequest,
    service: FilePreviewService = Depends(get_preview_service)
):
    """Preview first N rows of uploaded data"""
    try:
        result = service.get_preview(request.file_ids, request.rows)
        return PreviewResponse(**result)
    except ValueError as e:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail=f"خطا در پیش‌نمایش: {str(e)}")

