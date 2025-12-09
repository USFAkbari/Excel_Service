"""
Find and replace processor
"""
import pandas as pd


def process(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    """
    Find and replace text in specified columns
    
    Args:
        df: DataFrame to process
        config: Configuration dictionary with 'find_replace_rules' key
        
    Returns:
        DataFrame with replacements applied
    """
    if df.empty:
        return df
    
    find_replace_rules = config.get('find_replace_rules', [])
    if not find_replace_rules:
        return df
    
    df = df.copy()
    
    for rule in find_replace_rules:
        col = rule.get('column')
        find_text = str(rule.get('find', ''))
        replace_text = str(rule.get('replace', ''))
        
        if col and col in df.columns:
            df[col] = df[col].astype(str).str.replace(find_text, replace_text, regex=False)
    
    return df

