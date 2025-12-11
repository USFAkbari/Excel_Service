"""
File download service
"""
import asyncio
from pathlib import Path
from fastapi.responses import FileResponse
from app.shared.storage import StorageManager


class FileDownloadService:
    """Service for file downloads"""
    
    def __init__(self, storage_manager: StorageManager):
        self.storage_manager = storage_manager
    
    def get_file_response(self, filename: str) -> FileResponse:
        """
        Get file response for download and schedule deletion after download
        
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
        
        # Schedule file deletion after download completes
        # Use a small delay to ensure file is fully sent before deletion
        asyncio.create_task(self._delete_file_after_download(file_path))
        
        return FileResponse(
            path=str(file_path),
            media_type=mimetype,
            filename=download_name
        )
    
    async def _delete_file_after_download(self, file_path: Path, delay: float = 5.0):
        """
        Delete file after download with a delay
        
        Args:
            file_path: Path to file to delete
            delay: Delay in seconds before deletion
        """
        await asyncio.sleep(delay)
        try:
            if file_path.exists():
                file_path.unlink()
        except Exception:
            # Ignore errors during deletion
            pass

