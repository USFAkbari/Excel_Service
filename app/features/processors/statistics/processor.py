"""
Statistics processor
"""
import pandas as pd
from typing import Optional


def get_statistics_summary(df: pd.DataFrame, columns: Optional[list[str]] = None) -> dict:
    """
    Generate statistics summary for numeric columns
    
    Args:
        df: DataFrame to analyze
        columns: List of column names to analyze (None = all numeric columns)
    
    Returns:
        Dictionary with statistics
    """
    if df.empty:
        return {}
    
    if columns is None:
        numeric_cols = df.select_dtypes(include=['int64', 'float64', 'int32', 'float32']).columns.tolist()
    else:
        numeric_cols = [col for col in columns if col in df.columns and df[col].dtype in ['int64', 'float64', 'int32', 'float32']]
    
    if not numeric_cols:
        return {}
    
    stats = {}
    for col in numeric_cols:
        stats[col] = {
            'count': int(df[col].count()),
            'sum': float(df[col].sum()) if df[col].dtype in ['int64', 'float64'] else None,
            'mean': float(df[col].mean()) if df[col].dtype in ['int64', 'float64'] else None,
            'min': float(df[col].min()) if df[col].dtype in ['int64', 'float64'] else None,
            'max': float(df[col].max()) if df[col].dtype in ['int64', 'float64'] else None,
            'std': float(df[col].std()) if df[col].dtype in ['int64', 'float64'] else None
        }
    
    return stats

