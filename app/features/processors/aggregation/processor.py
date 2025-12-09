"""
Aggregation processor
"""
import pandas as pd


def process(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    """
    Group by all columns except amount, then aggregate:
    - Sum of amount column -> Full-amount
    - Count of occurrences -> Count-pay
    
    Args:
        df: DataFrame to process
        config: Configuration dictionary with 'amount_column', 'amount_sum_name', 'amount_count_name' keys
        
    Returns:
        Aggregated DataFrame
    """
    if df.empty:
        return df
    
    amount_column = config.get('amount_column')
    sum_name = config.get('amount_sum_name', 'Full-amount')
    count_name = config.get('amount_count_name', 'Count-pay')
    
    if not amount_column or amount_column not in df.columns:
        return df
    
    df = df.copy()
    
    # Identify columns for grouping (all except amount)
    groupby_columns = [col for col in df.columns if col != amount_column]
    
    if not groupby_columns:
        return df
    
    # Group by all columns except Amount and aggregate
    aggregated_df = df.groupby(groupby_columns, as_index=False, dropna=False).agg({
        amount_column: ['sum', 'count']
    })
    
    # Flatten column names
    aggregated_df.columns = groupby_columns + [sum_name, count_name]
    
    return aggregated_df

