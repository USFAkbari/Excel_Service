"""
Calculated column processor
"""
import pandas as pd


def process(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    """
    Add a calculated column to dataframe
    
    Args:
        df: DataFrame to process
        config: Configuration dictionary with 'calculated_column' key containing:
            - column_name: Name of new column
            - formula_type: Type of calculation
            - columns: List of column names to use
            - operation: Additional operation parameter
        
    Returns:
        DataFrame with new calculated column
    """
    if df.empty:
        return df
    
    calc_options = config.get('calculated_column', {})
    if not calc_options:
        return df
    
    column_name = calc_options.get('column_name')
    formula_type = calc_options.get('formula_type')
    columns = calc_options.get('columns', [])
    
    if not column_name or not formula_type or not columns:
        return df
    
    df = df.copy()
    
    # Filter to only existing columns
    valid_columns = [col for col in columns if col in df.columns]
    
    if not valid_columns:
        return df
    
    if formula_type == 'sum':
        df[column_name] = df[valid_columns].sum(axis=1, numeric_only=True)
    elif formula_type == 'average':
        df[column_name] = df[valid_columns].mean(axis=1, numeric_only=True)
    elif formula_type == 'concat':
        df[column_name] = df[valid_columns].astype(str).agg(' '.join, axis=1)
    elif formula_type == 'subtract' and len(valid_columns) == 2:
        df[column_name] = pd.to_numeric(df[valid_columns[0]], errors='coerce') - pd.to_numeric(df[valid_columns[1]], errors='coerce')
    elif formula_type == 'multiply' and len(valid_columns) == 2:
        df[column_name] = pd.to_numeric(df[valid_columns[0]], errors='coerce') * pd.to_numeric(df[valid_columns[1]], errors='coerce')
    elif formula_type == 'divide' and len(valid_columns) == 2:
        df[column_name] = pd.to_numeric(df[valid_columns[0]], errors='coerce') / pd.to_numeric(df[valid_columns[1]], errors='coerce').replace(0, pd.NA)
    elif formula_type == 'count':
        df[column_name] = df[valid_columns].count(axis=1)
    elif formula_type == 'max':
        df[column_name] = df[valid_columns].max(axis=1, numeric_only=True)
    elif formula_type == 'min':
        df[column_name] = df[valid_columns].min(axis=1, numeric_only=True)
    
    return df

