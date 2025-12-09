"""
File cleanup utilities
"""
from pathlib import Path
from app.config import settings


def cleanup_file(file_path: Path) -> bool:
    """Cleanup a single file"""
    try:
        if file_path.exists():
            file_path.unlink()
            return True
    except Exception:
        pass
    return False


def cleanup_files(file_paths: list[Path]) -> int:
    """Cleanup multiple files, returns count of deleted files"""
    deleted = 0
    for file_path in file_paths:
        if cleanup_file(file_path):
            deleted += 1
    return deleted

