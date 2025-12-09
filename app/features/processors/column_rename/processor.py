"""
Column rename processor
"""
import pandas as pd


def process(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    """
    Rename columns in dataframe
    
    Args:
        df: DataFrame to process
        config: Configuration dictionary with 'rename_map' key
        
    Returns:
        DataFrame with renamed columns
    """
    if df.empty:
        return df
    
    rename_map = config.get('rename_map', {})
    if not rename_map:
        return df
    
    df = df.copy()
    # Only rename columns that exist
    valid_rename_map = {old: new for old, new in rename_map.items() if old in df.columns}
    
    if valid_rename_map:
        df = df.rename(columns=valid_rename_map)
    
    return df

