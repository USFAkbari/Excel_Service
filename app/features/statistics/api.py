"""
Statistics API routes
"""
from fastapi import APIRouter, Depends
from app.shared.storage import get_storage_manager, StorageManager
from app.features.statistics.service import StatisticsService
from app.features.statistics.models import StatisticsRequest, StatisticsResponse
from app.shared.responses import success_response, error_response


router = APIRouter()


def get_statistics_service(
    storage_manager: StorageManager = Depends(get_storage_manager)
) -> StatisticsService:
    """Dependency to get statistics service"""
    return StatisticsService(storage_manager)


@router.post("/statistics", response_model=StatisticsResponse)
async def get_statistics(
    request: StatisticsRequest,
    service: StatisticsService = Depends(get_statistics_service)
):
    """Get statistics summary for numeric columns"""
    try:
        result = service.get_statistics(request.file_ids, request.columns)
        return StatisticsResponse(**result)
    except ValueError as e:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail=f"خطا در محاسبه آمار: {str(e)}")

