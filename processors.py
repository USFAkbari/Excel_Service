"""
Core processing functions for Excel data manipulation
"""
import pandas as pd
from pathlib import Path
from utils import (
    read_excel_safe, 
    persian_to_english_number, 
    english_to_persian_number,
    detect_columns
)


def concatenate_files(file_paths):
    """
    Concatenate multiple Excel files into a single dataframe
    
    Args:
        file_paths: List of file paths to Excel files
        
    Returns:
        Combined DataFrame
    """
    all_dataframes = []
    
    for file_path in file_paths:
        try:
            df = read_excel_safe(file_path)
            if not df.empty:
                all_dataframes.append(df)
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
            continue
    
    if all_dataframes:
        combined_df = pd.concat(all_dataframes, ignore_index=True)
        return combined_df
    else:
        return pd.DataFrame()


def find_duplicates_and_merge(df, group_by_columns=None):
    """
    Find duplicate rows based on specified columns and merge them
    
    Args:
        df: DataFrame to process
        group_by_columns: List of column names to group by (default: auto-detect name and phone)
        
    Returns:
        DataFrame with duplicates merged
    """
    if df.empty:
        return df
    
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


def sort_by_column(df, sort_column, ascending=True):
    """
    Sort dataframe by specified column
    
    Args:
        df: DataFrame to sort
        sort_column: Column name to sort by
        ascending: Sort direction (True for ascending, False for descending)
        
    Returns:
        Sorted DataFrame
    """
    if df.empty or sort_column not in df.columns:
        return df
    
    return df.sort_values(by=sort_column, ascending=ascending).reset_index(drop=True)


def convert_numbers_in_dataframe(df, to_persian=False, columns=None):
    """
    Convert numbers in dataframe columns between Persian and English
    
    Args:
        df: DataFrame to process
        to_persian: If True, convert English to Persian; if False, convert Persian to English
        columns: List of column names to convert (None = all columns)
        
    Returns:
        DataFrame with converted numbers
    """
    df = df.copy()
    
    if columns is None:
        columns = df.columns.tolist()
    
    for col in columns:
        if col in df.columns:
            if to_persian:
                df[col] = df[col].apply(english_to_persian_number)
            else:
                df[col] = df[col].apply(persian_to_english_number)
    
    return df


def remove_empty_rows_columns(df, remove_rows=True, remove_columns=True):
    """
    Remove empty rows and/or columns from dataframe
    
    Args:
        df: DataFrame to process
        remove_rows: If True, remove rows where all values are empty
        remove_columns: If True, remove columns where all values are empty
    
    Returns:
        DataFrame with empty rows/columns removed
    """
    df = df.copy()
    
    if remove_rows:
        df = df.dropna(how='all')
    
    if remove_columns:
        df = df.dropna(axis=1, how='all')
    
    return df.reset_index(drop=True)


def filter_data(df, filter_rules):
    """
    Filter dataframe based on column conditions
    
    Args:
        df: DataFrame to filter
        filter_rules: List of filter rules, each rule is a dict:
            - column: column name
            - operator: 'equals', 'contains', 'greater_than', 'less_than', 'greater_equal', 'less_equal', 'not_equals'
            - value: value to compare
    
    Returns:
        Filtered DataFrame
    """
    if df.empty or not filter_rules:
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


def remove_columns(df, columns_to_remove):
    """
    Remove specified columns from dataframe
    
    Args:
        df: DataFrame to process
        columns_to_remove: List of column names to remove
    
    Returns:
        DataFrame with columns removed
    """
    if df.empty:
        return df
    
    df = df.copy()
    columns_to_remove = [col for col in columns_to_remove if col in df.columns]
    
    if columns_to_remove:
        df = df.drop(columns=columns_to_remove)
    
    return df


def rename_columns(df, rename_map):
    """
    Rename columns in dataframe
    
    Args:
        df: DataFrame to process
        rename_map: Dictionary mapping old column names to new column names
    
    Returns:
        DataFrame with renamed columns
    """
    if df.empty or not rename_map:
        return df
    
    df = df.copy()
    # Only rename columns that exist
    valid_rename_map = {old: new for old, new in rename_map.items() if old in df.columns}
    
    if valid_rename_map:
        df = df.rename(columns=valid_rename_map)
    
    return df


def add_calculated_column(df, column_name, formula_type, columns, operation=None):
    """
    Add a calculated column to dataframe
    
    Args:
        df: DataFrame to process
        column_name: Name of new column
        formula_type: Type of calculation ('sum', 'average', 'concat', 'subtract', 'multiply', 'divide', 'custom')
        columns: List of column names to use in calculation
        operation: Additional operation parameter (for custom formulas)
    
    Returns:
        DataFrame with new calculated column
    """
    if df.empty or not columns:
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


def split_data(df, split_type, split_column=None, split_value=None, max_rows_per_file=None):
    """
    Split dataframe into multiple dataframes
    
    Args:
        df: DataFrame to split
        split_type: 'by_column' or 'by_row_count'
        split_column: Column name to split by (for by_column)
        split_value: Value to split on (for by_column)
        max_rows_per_file: Maximum rows per file (for by_row_count)
    
    Returns:
        List of DataFrames
    """
    if df.empty:
        return [df]
    
    if split_type == 'by_column' and split_column and split_column in df.columns:
        if split_value:
            df1 = df[df[split_column] == split_value].copy()
            df2 = df[df[split_column] != split_value].copy()
            return [df1, df2]
        else:
            # Split by unique values
            return [group for _, group in df.groupby(split_column)]
    elif split_type == 'by_row_count' and max_rows_per_file:
        return [df[i:i+max_rows_per_file] for i in range(0, len(df), max_rows_per_file)]
    
    return [df]


def get_statistics_summary(df, columns=None):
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


def find_and_replace(df, find_replace_rules):
    """
    Find and replace text in specified columns
    
    Args:
        df: DataFrame to process
        find_replace_rules: List of rules, each rule is a dict:
            - column: column name
            - find: text to find
            - replace: text to replace with
    
    Returns:
        DataFrame with replacements applied
    """
    if df.empty or not find_replace_rules:
        return df
    
    df = df.copy()
    
    for rule in find_replace_rules:
        col = rule.get('column')
        find_text = str(rule.get('find', ''))
        replace_text = str(rule.get('replace', ''))
        
        if col and col in df.columns:
            df[col] = df[col].astype(str).str.replace(find_text, replace_text, regex=False)
    
    return df


def reorder_columns(df, column_order):
    """
    Reorder columns in dataframe
    
    Args:
        df: DataFrame to process
        column_order: List of column names in desired order
    
    Returns:
        DataFrame with reordered columns
    """
    if df.empty:
        return df
    
    # Only include columns that exist
    valid_order = [col for col in column_order if col in df.columns]
    # Add any remaining columns that weren't in the order list
    remaining_cols = [col for col in df.columns if col not in valid_order]
    
    new_order = valid_order + remaining_cols
    return df[new_order]


def remove_unnamed_columns(df):
    """
    Remove Unnamed columns (usually empty index columns)
    
    Args:
        df: DataFrame to process
    
    Returns:
        DataFrame with Unnamed columns removed
    """
    if df.empty:
        return df
    
    df = df.copy()
    # Remove columns that start with 'Unnamed'
    df = df.loc[:, ~df.columns.str.contains('^Unnamed', case=False)]
    return df


def remove_specific_columns_case_insensitive(df, columns_to_remove):
    """
    Remove specific columns case-insensitively
    
    Args:
        df: DataFrame to process
        columns_to_remove: List of column names to remove (case-insensitive)
    
    Returns:
        DataFrame with specified columns removed
    """
    if df.empty or not columns_to_remove:
        return df
    
    df = df.copy()
    existing_columns = [col.lower() for col in df.columns]
    removed_cols = []
    
    for col_to_remove in columns_to_remove:
        # Find matching column (case-insensitive)
        matching_cols = [col for col in df.columns if col.lower() == col_to_remove.lower()]
        if matching_cols:
            df = df.drop(columns=matching_cols)
            removed_cols.extend(matching_cols)
    
    return df


def normalize_amount_column(df, target_name='Amount'):
    """
    Find and normalize amount column to target name
    
    Args:
        df: DataFrame to process
        target_name: Target column name (default: 'Amount')
    
    Returns:
        DataFrame with normalized amount column, or None if no amount column found
    """
    if df.empty:
        return df
    
    df = df.copy()
    
    # Find amount column (case-insensitive)
    amount_col = None
    for col in df.columns:
        if col.lower() == 'amount' or col.lower() == target_name.lower():
            amount_col = col
            break
    
    if amount_col is None:
        return None  # No amount column found
    
    # Rename to target name if different
    if amount_col != target_name:
        df = df.rename(columns={amount_col: target_name})
    
    return df


def aggregate_by_amount(df, amount_column='Amount', sum_name='Full-amount', count_name='Count-pay'):
    """
    Group by all columns except amount, then aggregate:
    - Sum of amount column -> Full-amount
    - Count of occurrences -> Count-pay
    
    Args:
        df: DataFrame to process
        amount_column: Name of amount column
        sum_name: Name for sum column
        count_name: Name for count column
    
    Returns:
        Aggregated DataFrame
    """
    if df.empty or amount_column not in df.columns:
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


def exclude_by_mobile(df, exclusion_file_path, mobile_column='mobile', exclusion_mobile_column=None):
    """
    Exclude records from dataframe based on mobile numbers in exclusion file
    
    Args:
        df: DataFrame to process
        exclusion_file_path: Path to Excel file with mobile numbers to exclude
        mobile_column: Column name in main dataframe containing mobile numbers
        exclusion_mobile_column: Column name in exclusion file (auto-detected if None)
    
    Returns:
        DataFrame with excluded records removed
    """
    if df.empty or mobile_column not in df.columns:
        return df
    
    try:
        from utils import read_excel_safe
        
        # Read exclusion file
        df_exclusion = read_excel_safe(exclusion_file_path)
        
        if df_exclusion.empty:
            return df
        
        # Find mobile column in exclusion file if not specified
        if exclusion_mobile_column is None:
            exclusion_mobile_column = None
            for col in df_exclusion.columns:
                col_lower = str(col).lower()
                if 'mobile' in col_lower or 'موبایل' in str(col) or 'phone' in col_lower or 'تلفن' in str(col):
                    exclusion_mobile_column = col
                    break
        
        if exclusion_mobile_column is None:
            return df  # Could not find mobile column in exclusion file
        
        df = df.copy()
        
        # Convert mobile to numeric for comparison (remove formatting differences)
        df['_temp_mobile_clean'] = pd.to_numeric(df[mobile_column], errors='coerce')
        df_exclusion['_temp_mobile_clean'] = pd.to_numeric(df_exclusion[exclusion_mobile_column], errors='coerce')
        
        # Remove records that match exclusion mobile numbers
        before_removal = len(df)
        df = df[~df['_temp_mobile_clean'].isin(df_exclusion['_temp_mobile_clean'])]
        df = df.drop(columns=['_temp_mobile_clean'])
        
        return df
        
    except Exception as e:
        print(f"Error in exclude_by_mobile: {e}")
        return df


def convert_data_types(df, type_conversions):
    """
    Convert data types of specified columns
    
    Args:
        df: DataFrame to process
        type_conversions: Dictionary mapping column names to target types:
            - 'int', 'float', 'str', 'datetime', 'bool'
    
    Returns:
        DataFrame with converted data types
    """
    if df.empty or not type_conversions:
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


def process_excel_files(file_paths, options):
    """
    Main processing function that applies all selected operations
    
    Args:
        file_paths: List of Excel file paths
        options: Dictionary with processing options (all previous options plus new ones)
    
    Returns:
        Processed DataFrame or list of DataFrames (if split)
    """
    # Step 1: Concatenate files
    if options.get('concatenate', True) or len(file_paths) > 1:
        df = concatenate_files(file_paths)
    else:
        # Single file, just read it
        df = read_excel_safe(file_paths[0])
    
    if df.empty:
        return df
    
    # Step 2: Remove Unnamed columns
    if options.get('remove_unnamed_columns', False):
        df = remove_unnamed_columns(df)
    
    # Step 3: Remove specific columns (case-insensitive)
    if options.get('remove_specific_columns', False) and options.get('specific_columns_to_remove'):
        df = remove_specific_columns_case_insensitive(df, options.get('specific_columns_to_remove', []))
    
    # Step 4: Normalize amount column
    if options.get('normalize_amount', False):
        normalized_df = normalize_amount_column(df, options.get('amount_target_name', 'Amount'))
        if normalized_df is not None:
            df = normalized_df
        # If no amount column found and it's required, return empty or skip
    
    # Step 5: Remove empty rows/columns
    if options.get('remove_empty_rows', False) or options.get('remove_empty_columns', False):
        df = remove_empty_rows_columns(df, 
                                     remove_rows=options.get('remove_empty_rows', False),
                                     remove_columns=options.get('remove_empty_columns', False))
    
    # Step 3: Filter data
    if options.get('filter', False) and options.get('filter_rules'):
        df = filter_data(df, options.get('filter_rules', []))
    
    # Step 4: Remove columns
    if options.get('remove_columns', False) and options.get('columns_to_remove'):
        df = remove_columns(df, options.get('columns_to_remove', []))
    
    # Step 5: Rename columns
    if options.get('rename_columns', False) and options.get('rename_map'):
        df = rename_columns(df, options.get('rename_map', {}))
    
    # Step 6: Find and replace
    if options.get('find_replace', False) and options.get('find_replace_rules'):
        df = find_and_replace(df, options.get('find_replace_rules', []))
    
    # Step 7: Convert data types
    if options.get('convert_types', False) and options.get('type_conversions'):
        df = convert_data_types(df, options.get('type_conversions', {}))
    
    # Step 8: Reorder columns
    if options.get('reorder_columns', False) and options.get('column_order'):
        df = reorder_columns(df, options.get('column_order', []))
    
    # Step 9: Add calculated column
    if options.get('add_calculated_column', False):
        calc_options = options.get('calculated_column', {})
        if calc_options.get('column_name') and calc_options.get('formula_type'):
            df = add_calculated_column(df,
                                     calc_options.get('column_name'),
                                     calc_options.get('formula_type'),
                                     calc_options.get('columns', []),
                                     calc_options.get('operation'))
    
    # Step 10: Aggregate by amount (Data Mining 3 feature)
    if options.get('aggregate_by_amount', False):
        amount_col = options.get('amount_column', 'Amount')
        sum_name = options.get('amount_sum_name', 'Full-amount')
        count_name = options.get('amount_count_name', 'Count-pay')
        df = aggregate_by_amount(df, amount_col, sum_name, count_name)
    
    # Step 11: Exclude by mobile (Data Mining 3 feature)
    if options.get('exclude_by_mobile', False) and options.get('exclusion_file_path'):
        mobile_col = options.get('mobile_column', 'mobile')
        exclusion_mobile_col = options.get('exclusion_mobile_column', None)
        df = exclude_by_mobile(df, options.get('exclusion_file_path'), mobile_col, exclusion_mobile_col)
    
    # Step 12: Find duplicates and merge
    if options.get('find_duplicates', False):
        group_by = options.get('duplicate_group_by', None)
        df = find_duplicates_and_merge(df, group_by)
    
    # Step 13: Convert numbers
    if options.get('convert_to_english', False):
        convert_cols = options.get('convert_columns', None)
        df = convert_numbers_in_dataframe(df, to_persian=False, columns=convert_cols)
    
    if options.get('convert_to_persian', False):
        convert_cols = options.get('convert_columns', None)
        df = convert_numbers_in_dataframe(df, to_persian=True, columns=convert_cols)
    
    # Step 14: Sort
    if options.get('sort', False):
        sort_col = options.get('sort_column', None)
        sort_asc = options.get('sort_ascending', True)
        if sort_col and sort_col in df.columns:
            df = sort_by_column(df, sort_col, sort_asc)
    
    # Step 15: Split data (if requested)
    if options.get('split_data', False):
        split_options = options.get('split', {})
        split_dfs = split_data(df,
                              split_options.get('split_type'),
                              split_options.get('split_column'),
                              split_options.get('split_value'),
                              split_options.get('max_rows_per_file'))
        return split_dfs
    
    return df
