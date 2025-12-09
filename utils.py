"""
Utility functions for Excel processing
Includes number conversion, column detection, and safe Excel reading
"""
import pandas as pd
from pathlib import Path


def persian_to_english_number(text):
    """
    Convert Persian digits (۰-۹) to English digits (0-9)
    
    Args:
        text: String or number that may contain Persian digits
        
    Returns:
        String with English digits
    """
    if pd.isna(text) or text is None:
        return text
    
    text = str(text)
    persian_digits = '۰۱۲۳۴۵۶۷۸۹'
    english_digits = '0123456789'
    
    translation_table = str.maketrans(persian_digits, english_digits)
    return text.translate(translation_table)


def english_to_persian_number(text):
    """
    Convert English digits (0-9) to Persian digits (۰-۹)
    
    Args:
        text: String or number that may contain English digits
        
    Returns:
        String with Persian digits
    """
    if pd.isna(text) or text is None:
        return text
    
    text = str(text)
    english_digits = '0123456789'
    persian_digits = '۰۱۲۳۴۵۶۷۸۹'
    
    translation_table = str.maketrans(english_digits, persian_digits)
    return text.translate(translation_table)


def read_excel_safe(file_path):
    """
    Safely read an Excel file, handling both .xls and .xlsx formats
    
    Args:
        file_path: Path to Excel file
        
    Returns:
        DataFrame
    """
    try:
        # Try reading with openpyxl engine (works for .xlsx)
        df = pd.read_excel(file_path, engine='openpyxl')
    except:
        try:
            # Try with xlrd engine for older .xls files
            df = pd.read_excel(file_path, engine='xlrd')
        except:
            # Last resort: try without specifying engine
            df = pd.read_excel(file_path)
    
    # Convert column names to strings and strip whitespace
    df.columns = [str(col).strip() if col is not None else str(col) for col in df.columns]
    return df


def get_name_column_name(df):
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


def get_phone_column_name(df):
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


def get_count_column_name(df):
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


def has_count_column(df):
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


def detect_columns(df):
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
