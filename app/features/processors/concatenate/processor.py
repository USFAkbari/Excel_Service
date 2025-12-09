"""
Concatenate files processor
"""
import pandas as pd
from pathlib import Path
from app.shared.excel import read_excel_safe


def process(file_paths: list[Path | str], config: dict) -> pd.DataFrame:
    """
    Concatenate multiple Excel files into a single dataframe
    
    Args:
        file_paths: List of file paths to Excel files
        config: Configuration dictionary (not used for concatenate)
        
    Returns:
        Combined DataFrame
    """
    all_dataframes = []
    
    for file_path in file_paths:
        try:
            df = read_excel_safe(file_path)
            if not df.empty:
                all_dataframes.append(df)
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
            continue
    
    if all_dataframes:
        combined_df = pd.concat(all_dataframes, ignore_index=True)
        return combined_df
    else:
        return pd.DataFrame()

