"""
Column removal processor
"""
import pandas as pd


def process(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    """
    Remove specified columns from dataframe
    
    Args:
        df: DataFrame to process
        config: Configuration dictionary with 'columns_to_remove' or 'specific_columns_to_remove' key
        
    Returns:
        DataFrame with columns removed
    """
    if df.empty:
        return df
    
    df = df.copy()
    
    # Handle regular column removal
    columns_to_remove = config.get('columns_to_remove', [])
    if columns_to_remove:
        columns_to_remove = [col for col in columns_to_remove if col in df.columns]
        if columns_to_remove:
            df = df.drop(columns=columns_to_remove)
    
    # Handle specific column removal (case-insensitive)
    specific_columns = config.get('specific_columns_to_remove', [])
    if specific_columns:
        existing_columns = [col.lower() for col in df.columns]
        removed_cols = []
        
        for col_to_remove in specific_columns:
            matching_cols = [col for col in df.columns if col.lower() == col_to_remove.lower()]
            if matching_cols:
                df = df.drop(columns=matching_cols)
                removed_cols.extend(matching_cols)
    
    # Handle unnamed columns removal
    if config.get('remove_unnamed_columns', False):
        df = df.loc[:, ~df.columns.str.contains('^Unnamed', case=False)]
    
    # Handle empty columns removal
    if config.get('remove_empty_columns', False):
        df = df.dropna(axis=1, how='all')
    
    return df

