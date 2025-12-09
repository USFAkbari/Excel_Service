"""
Amount normalization processor
"""
import pandas as pd


def process(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    """
    Normalize column name to target name
    
    Args:
        df: DataFrame to process
        config: Configuration dictionary with 'normalize_source_column' and 'amount_target_name' keys
        
    Returns:
        DataFrame with normalized column name, or original if source column not found
    """
    if df.empty:
        return df
    
    df = df.copy()
    source_column = config.get('normalize_source_column')
    target_name = config.get('amount_target_name')  # Keep for backward compatibility
    
    # If source_column is specified, use it directly
    if source_column:
        if source_column not in df.columns:
            return df  # Source column not found
        
        # Rename to target name if different and target name is provided
        if target_name and source_column != target_name:
            df = df.rename(columns={source_column: target_name})
        return df
    
    # Fallback to old behavior for backward compatibility
    if not target_name:
        return df
    
    # Find column (case-insensitive)
    source_col = None
    for col in df.columns:
        if col.lower() == 'amount' or col.lower() == target_name.lower():
            source_col = col
            break
    
    if source_col is None:
        return df  # No matching column found
    
    # Rename to target name if different
    if source_col != target_name:
        df = df.rename(columns={source_col: target_name})
    
    return df

