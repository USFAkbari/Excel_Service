"""
Filtering processor
"""
import pandas as pd


def process(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    """
    Filter dataframe based on column conditions
    
    Args:
        df: DataFrame to filter
        config: Configuration dictionary with 'filter_rules' key
        
    Returns:
        Filtered DataFrame
    """
    if df.empty:
        return df
    
    filter_rules = config.get('filter_rules', [])
    if not filter_rules:
        return df
    
    df = df.copy()
    
    for rule in filter_rules:
        col = rule.get('column')
        operator = rule.get('operator', 'equals')
        value = rule.get('value')
        
        if col not in df.columns:
            continue
        
        if operator == 'equals':
            df = df[df[col] == value]
        elif operator == 'not_equals':
            df = df[df[col] != value]
        elif operator == 'contains':
            df = df[df[col].astype(str).str.contains(str(value), na=False)]
        elif operator == 'greater_than':
            df = df[pd.to_numeric(df[col], errors='coerce') > float(value)]
        elif operator == 'less_than':
            df = df[pd.to_numeric(df[col], errors='coerce') < float(value)]
        elif operator == 'greater_equal':
            df = df[pd.to_numeric(df[col], errors='coerce') >= float(value)]
        elif operator == 'less_equal':
            df = df[pd.to_numeric(df[col], errors='coerce') <= float(value)]
    
    return df.reset_index(drop=True)

