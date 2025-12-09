"""
Column detection utilities
"""
import pandas as pd


def get_name_column_name(df: pd.DataFrame) -> str | None:
    """Get the actual name of the name column (case-insensitive match, including Persian)."""
    persian_name_variants = ['نام و نام خانوادگی', 'نام', 'نام خانوادگی']
    
    # First, try exact matches
    for col in df.columns:
        col_str = str(col).strip()
        col_lower = col_str.lower()
        if col_lower == 'name' or col_str in persian_name_variants:
            return col
    
    # If no exact match, find a column that's not phone, not count, and contains text data
    phone_col = get_phone_column_name(df)
    count_col = get_count_column_name(df)
    
    for col in df.columns:
        if col not in [phone_col, count_col]:
            # Check if this column has text/object data type (likely a name column)
            if df[col].dtype == 'object' or str(df[col].dtype) == 'object':
                # Exclude columns that look like phone numbers
                col_str = str(col)
                if not (col_str.startswith('+98') or (col_str.replace('+', '').replace('-', '').isdigit() and len(col_str.replace('+', '').replace('-', '')) >= 10)):
                    return col
    
    return None


def get_phone_column_name(df: pd.DataFrame) -> str | None:
    """Get the actual name of the phone column (case-insensitive match, including Persian)."""
    persian_phone_variants = ['شماره تماس', 'تلفن', 'موبایل']
    
    for col in df.columns:
        col_str = str(col)
        col_lower = col_str.lower()
        if col_lower == 'phone' or col in persian_phone_variants:
            return col
        # Check if column name looks like a phone number (starts with +98 or is all digits)
        if col_str.startswith('+98') or (col_str.replace('+', '').replace('-', '').isdigit() and len(col_str.replace('+', '').replace('-', '')) >= 10):
            return col
    
    return None


def get_count_column_name(df: pd.DataFrame) -> str | None:
    """Get the actual name of the count column (case-insensitive match, including Persian)."""
    persian_count_variants = ['تعداد', 'تعداد اعلام حضور', 'شمارش']
    
    for col in df.columns:
        col_str = str(col)
        col_lower = col_str.lower()
        if col_lower == 'count':
            return col
        if col_str in persian_count_variants:
            return col
        # Check if column name is a number (like 90, 40, etc.) - might be a count value
        if str(col_str).strip().isdigit():
            return col
    
    return None


def has_count_column(df: pd.DataFrame) -> bool:
    """Check if dataframe has a 'count' column (case-insensitive, including Persian)."""
    persian_count_variants = ['تعداد', 'تعداد اعلام حضور', 'شمارش']
    
    columns_lower = [str(col).lower() for col in df.columns]
    if 'count' in columns_lower:
        return True
    
    # Check for Persian variants
    for col in df.columns:
        if col in persian_count_variants:
            return True
    
    return False


def detect_columns(df: pd.DataFrame) -> dict[str, str | None]:
    """
    Detect common columns in a dataframe (name, phone, count)
    
    Returns:
        dict with detected column names
    """
    return {
        'name': get_name_column_name(df),
        'phone': get_phone_column_name(df),
        'count': get_count_column_name(df)
    }

