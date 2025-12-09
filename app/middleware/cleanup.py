"""
Background cleanup tasks for temporary files
"""
import asyncio
from pathlib import Path
from datetime import datetime, timedelta
from app.config import settings


async def cleanup_old_files():
    """Clean up old temporary files"""
    current_time = datetime.now()
    ttl = timedelta(seconds=settings.file_ttl_seconds)
    
    # Clean uploads folder
    for file_path in settings.upload_folder.glob("*"):
        if file_path.is_file():
            file_age = datetime.fromtimestamp(file_path.stat().st_mtime)
            if current_time - file_age > ttl:
                try:
                    file_path.unlink()
                except Exception:
                    pass
    
    # Clean output folder
    for file_path in settings.output_folder.glob("*"):
        if file_path.is_file():
            file_age = datetime.fromtimestamp(file_path.stat().st_mtime)
            if current_time - file_age > ttl:
                try:
                    file_path.unlink()
                except Exception:
                    pass


async def start_cleanup_task():
    """Start periodic cleanup task"""
    while True:
        await asyncio.sleep(3600)  # Run every hour
        await cleanup_old_files()

