"""
Processing API routes
"""
from fastapi import APIRouter, Depends
from app.shared.storage import get_storage_manager, StorageManager
from app.features.processing.service import ProcessingService
from app.features.processing.models import ProcessingRequest, ProcessingResponse
from app.shared.responses import success_response, error_response


router = APIRouter()


def get_processing_service(
    storage_manager: StorageManager = Depends(get_storage_manager)
) -> ProcessingService:
    """Dependency to get processing service"""
    return ProcessingService(storage_manager)


@router.post("/process", response_model=ProcessingResponse)
async def process_files(
    request: ProcessingRequest,
    service: ProcessingService = Depends(get_processing_service)
):
    """Process uploaded files based on selected options"""
    try:
        # Convert request to options dict
        options = request.model_dump(exclude={'file_ids', 'output_format'})
        options['output_format'] = request.output_format
        
        result = service.process_files(request.file_ids, options)
        return ProcessingResponse(**result)
    except ValueError as e:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail=f"خطا در پردازش: {str(e)}")

