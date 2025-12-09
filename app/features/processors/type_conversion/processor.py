"""
Type conversion processor
"""
import pandas as pd


def process(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    """
    Convert data types of specified columns
    
    Args:
        df: DataFrame to process
        config: Configuration dictionary with 'type_conversions' key
        
    Returns:
        DataFrame with converted data types
    """
    if df.empty:
        return df
    
    type_conversions = config.get('type_conversions', {})
    if not type_conversions:
        return df
    
    df = df.copy()
    
    for col, target_type in type_conversions.items():
        if col not in df.columns:
            continue
        
        try:
            if target_type == 'int':
                df[col] = pd.to_numeric(df[col], errors='coerce').astype('Int64')
            elif target_type == 'float':
                df[col] = pd.to_numeric(df[col], errors='coerce')
            elif target_type == 'str':
                df[col] = df[col].astype(str)
            elif target_type == 'datetime':
                df[col] = pd.to_datetime(df[col], errors='coerce')
            elif target_type == 'bool':
                df[col] = df[col].astype(bool)
        except Exception as e:
            print(f"Error converting column {col} to {target_type}: {e}")
            continue
    
    return df

