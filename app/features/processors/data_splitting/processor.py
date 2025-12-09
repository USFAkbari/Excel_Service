"""
Data splitting processor
"""
import pandas as pd


def process(df: pd.DataFrame, config: dict) -> pd.DataFrame | list[pd.DataFrame]:
    """
    Split dataframe into multiple dataframes
    
    Args:
        df: DataFrame to split
        config: Configuration dictionary with 'split' key containing:
            - split_type: 'by_column' or 'by_row_count'
            - split_column: Column name to split by (for by_column)
            - split_value: Value to split on (for by_column)
            - max_rows_per_file: Maximum rows per file (for by_row_count)
        
    Returns:
        List of DataFrames or single DataFrame
    """
    if df.empty:
        return [df]
    
    split_options = config.get('split', {})
    split_type = split_options.get('split_type')
    
    if split_type == 'by_column':
        split_column = split_options.get('split_column')
        split_value = split_options.get('split_value')
        
        if split_column and split_column in df.columns:
            if split_value:
                df1 = df[df[split_column] == split_value].copy()
                df2 = df[df[split_column] != split_value].copy()
                return [df1, df2]
            else:
                # Split by unique values
                return [group for _, group in df.groupby(split_column)]
    
    elif split_type == 'by_row_count':
        max_rows_per_file = split_options.get('max_rows_per_file')
        if max_rows_per_file:
            return [df[i:i+max_rows_per_file] for i in range(0, len(df), max_rows_per_file)]
    
    return [df]

