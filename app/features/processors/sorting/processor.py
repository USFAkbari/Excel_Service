"""
Sorting processor
"""
import pandas as pd


def process(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    """
    Sort dataframe by specified column
    
    Args:
        df: DataFrame to sort
        config: Configuration dictionary with 'sort_column' and 'sort_ascending' keys
        
    Returns:
        Sorted DataFrame
    """
    if df.empty:
        return df
    
    sort_column = config.get('sort_column', None)
    ascending = config.get('sort_ascending', True)
    
    if sort_column and sort_column in df.columns:
        return df.sort_values(by=sort_column, ascending=ascending).reset_index(drop=True)
    
    return df

