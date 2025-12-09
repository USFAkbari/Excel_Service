"""
File storage manager for stateless file handling
"""
import uuid
from pathlib import Path
from typing import Optional
from werkzeug.utils import secure_filename
from app.config import settings


class StorageManager:
    """Manages file storage with temporary file IDs"""
    
    def __init__(self):
        self.upload_folder = settings.upload_folder
        self.output_folder = settings.output_folder
        self.allowed_extensions = settings.allowed_extensions
    
    def allowed_file(self, filename: str) -> bool:
        """Check if file extension is allowed"""
        if not filename or '.' not in filename:
            return False
        ext = filename.rsplit('.', 1)[1].lower()
        return ext in self.allowed_extensions
    
    def save_uploaded_file(self, file_content: bytes, original_filename: str) -> tuple[str, Path]:
        """
        Save uploaded file and return (file_id, file_path)
        
        Args:
            file_content: File content as bytes
            original_filename: Original filename
            
        Returns:
            Tuple of (file_id, file_path)
        """
        if not self.allowed_file(original_filename):
            raise ValueError(f"File extension not allowed: {original_filename}")
        
        # Generate unique file ID
        file_id = str(uuid.uuid4())
        
        # Create secure filename
        secure_name = secure_filename(original_filename)
        unique_filename = f"{file_id}_{secure_name}"
        file_path = self.upload_folder / unique_filename
        
        # Save file
        file_path.write_bytes(file_content)
        
        return file_id, file_path
    
    def get_file_path(self, file_id: str) -> Optional[Path]:
        """
        Get file path by file ID
        
        Args:
            file_id: File ID
            
        Returns:
            File path if found, None otherwise
        """
        # Find file with matching ID prefix
        for file_path in self.upload_folder.glob(f"{file_id}_*"):
            if file_path.is_file():
                return file_path
        return None
    
    def get_output_file_path(self, filename: str) -> Path:
        """
        Get output file path
        
        Args:
            filename: Output filename
            
        Returns:
            Output file path
        """
        return self.output_folder / secure_filename(filename)
    
    def delete_file(self, file_path: Path) -> bool:
        """
        Delete a file
        
        Args:
            file_path: Path to file
            
        Returns:
            True if deleted, False otherwise
        """
        try:
            if file_path.exists():
                file_path.unlink()
                return True
        except Exception:
            pass
        return False
    
    def cleanup_file(self, file_id: str) -> bool:
        """
        Cleanup file by file ID
        
        Args:
            file_id: File ID
            
        Returns:
            True if cleaned up, False otherwise
        """
        file_path = self.get_file_path(file_id)
        if file_path:
            return self.delete_file(file_path)
        return False


# Global storage manager instance
_storage_manager: Optional[StorageManager] = None


def get_storage_manager() -> StorageManager:
    """Get or create storage manager instance"""
    global _storage_manager
    if _storage_manager is None:
        _storage_manager = StorageManager()
    return _storage_manager

