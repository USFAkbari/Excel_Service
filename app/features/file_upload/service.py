"""
File upload service
"""
from fastapi import UploadFile
from typing import List
from app.shared.storage import StorageManager
from app.shared.excel import read_excel_safe, detect_columns
from app.shared.responses import error_response


class FileUploadService:
    """Service for handling file uploads"""
    
    def __init__(self, storage_manager: StorageManager):
        self.storage_manager = storage_manager
    
    async def upload_files(self, files: List[UploadFile]) -> dict:
        """
        Upload files and return file information
        
        Args:
            files: List of uploaded files
            
        Returns:
            Dictionary with upload results
        """
        if not files:
            raise ValueError("هیچ فایلی ارسال نشده است")
        
        uploaded_file_ids = []
        uploaded_paths = []
        
        for file in files:
            if not file.filename:
                continue
            
            if not self.storage_manager.allowed_file(file.filename):
                continue
            
            # Read file content
            content = await file.read()
            
            # Save file
            file_id, file_path = self.storage_manager.save_uploaded_file(
                content, file.filename
            )
            
            uploaded_file_ids.append(file_id)
            uploaded_paths.append(file_path)
        
        if not uploaded_file_ids:
            raise ValueError("فایل‌های معتبری یافت نشد")
        
        # Read first file to get columns
        try:
            df = read_excel_safe(uploaded_paths[0])
            columns = df.columns.tolist()
            
            # Detect common columns
            detected = detect_columns(df)
            
            return {
                "success": True,
                "file_ids": uploaded_file_ids,
                "columns": columns,
                "detected_columns": {
                    "name": detected["name"],
                    "phone": detected["phone"],
                    "count": detected["count"]
                },
                "message": f"{len(uploaded_file_ids)} فایل با موفقیت آپلود شد"
            }
        except Exception as e:
            # Cleanup uploaded files on error
            for file_path in uploaded_paths:
                self.storage_manager.delete_file(file_path)
            raise ValueError(f"خطا در خواندن فایل: {str(e)}")
    
    async def upload_exclusion_file(self, file: UploadFile) -> dict:
        """
        Upload exclusion file for mobile number exclusion
        
        Args:
            file: Exclusion file
            
        Returns:
            Dictionary with upload results
        """
        if not file.filename:
            raise ValueError("لطفا یک فایل انتخاب کنید")
        
        if not self.storage_manager.allowed_file(file.filename):
            raise ValueError("فایل معتبری یافت نشد")
        
        # Read file content
        content = await file.read()
        
        # Save file
        file_id, file_path = self.storage_manager.save_uploaded_file(
            content, file.filename
        )
        
        # Read file to get columns
        try:
            df = read_excel_safe(file_path)
            columns = df.columns.tolist()
            
            # Detect mobile column
            mobile_col = None
            for col in columns:
                col_lower = str(col).lower()
                if 'mobile' in col_lower or 'موبایل' in str(col) or 'phone' in col_lower or 'تلفن' in str(col):
                    mobile_col = col
                    break
            
            return {
                "success": True,
                "file_id": file_id,
                "columns": columns,
                "detected_mobile_column": mobile_col,
                "message": "فایل استثنا با موفقیت آپلود شد"
            }
        except Exception as e:
            # Cleanup on error
            self.storage_manager.delete_file(file_path)
            raise ValueError(f"خطا در خواندن فایل: {str(e)}")

