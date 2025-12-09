"""
Column reorder processor
"""
import pandas as pd


def process(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    """
    Reorder columns in dataframe
    
    Args:
        df: DataFrame to process
        config: Configuration dictionary with 'column_order' key
        
    Returns:
        DataFrame with reordered columns
    """
    if df.empty:
        return df
    
    column_order = config.get('column_order', [])
    if not column_order:
        return df
    
    # Only include columns that exist
    valid_order = [col for col in column_order if col in df.columns]
    # Add any remaining columns that weren't in the order list
    remaining_cols = [col for col in df.columns if col not in valid_order]
    
    new_order = valid_order + remaining_cols
    return df[new_order]

