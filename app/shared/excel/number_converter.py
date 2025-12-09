"""
Number conversion utilities (Persian/English digits)
"""
import pandas as pd


def persian_to_english_number(text) -> str:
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


def english_to_persian_number(text) -> str:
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

