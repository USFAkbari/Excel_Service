"""
File download service
"""
from pathlib import Path
from fastapi.responses import FileResponse
from app.shared.storage import StorageManager


class FileDownloadService:
    """Service for file downloads"""
    
    def __init__(self, storage_manager: StorageManager):
        self.storage_manager = storage_manager
    
    def get_file_response(self, filename: str) -> FileResponse:
        """
        Get file response for download
        
        Args:
            filename: Output filename
            
        Returns:
            FileResponse for download
        """
        file_path = self.storage_manager.get_output_file_path(filename)
        
        if not file_path.exists():
            raise ValueError("فایل یافت نشد")
        
        # Determine mimetype and download name
        if filename.endswith('.zip'):
            mimetype = 'application/zip'
            download_name = 'processed_result.zip'
        elif filename.endswith('.csv'):
            mimetype = 'text/csv'
            download_name = 'processed_result.csv'
        else:
            mimetype = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            download_name = 'processed_result.xlsx'
        
        return FileResponse(
            path=str(file_path),
            media_type=mimetype,
            filename=download_name
        )

