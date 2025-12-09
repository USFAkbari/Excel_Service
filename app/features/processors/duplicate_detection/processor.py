"""
Duplicate detection and merging processor
"""
import pandas as pd
from app.shared.excel import detect_columns


def process(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    """
    Find duplicate rows based on specified columns and merge them
    
    Args:
        df: DataFrame to process
        config: Configuration dictionary with 'duplicate_group_by' key
        
    Returns:
        DataFrame with duplicates merged
    """
    if df.empty:
        return df
    
    group_by_columns = config.get('duplicate_group_by', None)
    
    # Auto-detect columns if not provided
    if group_by_columns is None or len(group_by_columns) == 0:
        detected = detect_columns(df)
        group_by_columns = []
        if detected['name']:
            group_by_columns.append(detected['name'])
        if detected['phone']:
            group_by_columns.append(detected['phone'])
        
        # If still no columns found, use first two columns
        if len(group_by_columns) == 0:
            group_by_columns = list(df.columns[:2])
    
    # Ensure all group_by_columns exist in dataframe
    group_by_columns = [col for col in group_by_columns if col in df.columns]
    
    if len(group_by_columns) == 0:
        return df
    
    # Identify numeric columns (for summing)
    numeric_columns = df.select_dtypes(include=['int64', 'float64', 'int32', 'float32']).columns.tolist()
    numeric_columns = [col for col in numeric_columns if col not in group_by_columns]
    
    # Group by specified columns
    agg_dict = {}
    
    # Sum numeric columns
    for col in numeric_columns:
        agg_dict[col] = 'sum'
    
    # For non-numeric columns, take first value
    non_numeric_cols = [col for col in df.columns if col not in group_by_columns and col not in numeric_columns]
    for col in non_numeric_cols:
        agg_dict[col] = 'first'
    
    if agg_dict:
        grouped = df.groupby(group_by_columns, as_index=False).agg(agg_dict)
    else:
        grouped = df.groupby(group_by_columns, as_index=False).size().reset_index()
    
    # Count occurrences (Poyesh column)
    poyesh_counts = df.groupby(group_by_columns).size().reset_index(name='تعداد تکرار')
    
    # Merge Poyesh column
    if len(group_by_columns) > 0:
        result_df = grouped.merge(poyesh_counts, on=group_by_columns, how='left')
    else:
        result_df = grouped.copy()
        result_df['تعداد تکرار'] = 1
    
    return result_df

