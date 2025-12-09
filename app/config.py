"""
Application configuration
"""
import os
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""
    
    # Server settings
    host: str = os.getenv("HOST", "0.0.0.0")
    port: int = int(os.getenv("PORT", "5000"))
    debug: bool = os.getenv("FLASK_DEBUG", "0") == "1"
    
    # File storage settings
    upload_folder: Path = Path("uploads")
    output_folder: Path = Path("output")
    max_file_size: int = 100 * 1024 * 1024  # 100MB
    
    # Allowed file extensions
    allowed_extensions: set[str] = {"xlsx", "xls"}
    
    # File cleanup settings
    file_ttl_seconds: int = 3600  # 1 hour
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()

# Create directories if they don't exist
settings.upload_folder.mkdir(exist_ok=True)
settings.output_folder.mkdir(exist_ok=True)

