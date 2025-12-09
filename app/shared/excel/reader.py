"""
Safe Excel file reading utilities
"""
import pandas as pd
from pathlib import Path


def read_excel_safe(file_path: Path | str) -> pd.DataFrame:
    """
    Safely read an Excel file, handling both .xls and .xlsx formats
    
    Args:
        file_path: Path to Excel file
        
    Returns:
        DataFrame
    """
    file_path = Path(file_path)
    
    try:
        # Try reading with openpyxl engine (works for .xlsx)
        df = pd.read_excel(file_path, engine='openpyxl')
    except Exception:
        try:
            # Try with xlrd engine for older .xls files
            df = pd.read_excel(file_path, engine='xlrd')
        except Exception:
            # Last resort: try without specifying engine
            df = pd.read_excel(file_path)
    
    # Convert column names to strings and strip whitespace
    df.columns = [str(col).strip() if col is not None else str(col) for col in df.columns]
    return df

