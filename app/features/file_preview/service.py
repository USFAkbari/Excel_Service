"""
File preview service
"""
from app.shared.storage import StorageManager
from app.shared.excel import read_excel_safe


class FilePreviewService:
    """Service for file preview"""
    
    def __init__(self, storage_manager: StorageManager):
        self.storage_manager = storage_manager
    
    def get_preview(self, file_ids: list[str], rows: int = 10) -> dict:
        """
        Get preview of uploaded files
        
        Args:
            file_ids: List of file IDs
            rows: Number of rows to preview
            
        Returns:
            Dictionary with preview data
        """
        if not file_ids:
            raise ValueError("هیچ فایلی یافت نشد")
        
        # Read first file
        file_path = self.storage_manager.get_file_path(file_ids[0])
        if not file_path:
            raise ValueError("فایل یافت نشد")
        
        df = read_excel_safe(file_path)
        preview_rows = min(rows, len(df))
        
        preview_data = df.head(preview_rows).to_dict('records')
        columns = df.columns.tolist()
        
        return {
            "success": True,
            "preview": preview_data,
            "columns": columns,
            "total_rows": len(df),
            "preview_rows": preview_rows
        }

