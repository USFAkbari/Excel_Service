"""
Standard API response formatting
"""
from typing import Any, Optional
from fastapi.responses import JSONResponse


def success_response(
    data: Any = None,
    message: Optional[str] = None,
    status_code: int = 200
) -> JSONResponse:
    """Create a success response"""
    content = {"success": True}
    if data is not None:
        content["data"] = data
    if message:
        content["message"] = message
    return JSONResponse(status_code=status_code, content=content)


def error_response(
    error: str,
    error_code: Optional[str] = None,
    status_code: int = 400,
    details: Optional[Any] = None
) -> JSONResponse:
    """Create an error response"""
    content = {
        "success": False,
        "error": error
    }
    if error_code:
        content["error_code"] = error_code
    if details:
        content["details"] = details
    return JSONResponse(status_code=status_code, content=content)

