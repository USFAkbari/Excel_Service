"""
Empty row/column removal processor
"""
import pandas as pd


def process(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    """
    Remove empty rows and/or columns from dataframe
    
    Args:
        df: DataFrame to process
        config: Configuration dictionary with 'remove_empty_rows' and 'remove_empty_columns' keys
        
    Returns:
        DataFrame with empty rows/columns removed
    """
    if df.empty:
        return df
    
    df = df.copy()
    
    remove_rows = config.get('remove_empty_rows', False)
    remove_columns = config.get('remove_empty_columns', False)
    
    if remove_rows:
        df = df.dropna(how='all')
    
    if remove_columns:
        df = df.dropna(axis=1, how='all')
    
    return df.reset_index(drop=True)

