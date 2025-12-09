"""
Number conversion processor
"""
import pandas as pd
from app.shared.excel import persian_to_english_number, english_to_persian_number


def process(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    """
    Convert numbers in dataframe columns between Persian and English
    
    Args:
        df: DataFrame to process
        config: Configuration dictionary with 'convert_to_english', 'convert_to_persian', and 'convert_columns' keys
        
    Returns:
        DataFrame with converted numbers
    """
    if df.empty:
        return df
    
    df = df.copy()
    
    to_persian = config.get('convert_to_persian', False)
    columns = config.get('convert_columns', None)
    
    if columns is None:
        columns = df.columns.tolist()
    
    for col in columns:
        if col in df.columns:
            if to_persian:
                df[col] = df[col].apply(english_to_persian_number)
            else:
                df[col] = df[col].apply(persian_to_english_number)
    
    return df

