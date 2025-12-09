"""
Statistics service
"""
from typing import Optional
from app.shared.storage import StorageManager
from app.shared.excel import read_excel_safe
from app.features.processors.statistics import get_statistics_summary


class StatisticsService:
    """Service for statistics calculation"""
    
    def __init__(self, storage_manager: StorageManager):
        self.storage_manager = storage_manager
    
    def get_statistics(self, file_ids: list[str], columns: Optional[list[str]] = None) -> dict:
        """
        Get statistics summary for numeric columns
        
        Args:
            file_ids: List of file IDs
            columns: Optional list of columns to analyze
            
        Returns:
            Dictionary with statistics
        """
        if not file_ids:
            raise ValueError("هیچ فایلی یافت نشد")
        
        # Read first file
        file_path = self.storage_manager.get_file_path(file_ids[0])
        if not file_path:
            raise ValueError("فایل یافت نشد")
        
        df = read_excel_safe(file_path)
        stats = get_statistics_summary(df, columns)
        
        return {
            "success": True,
            "statistics": stats
        }

