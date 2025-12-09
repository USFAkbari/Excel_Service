"""
Mobile exclusion processor
"""
import pandas as pd
from app.shared.storage import StorageManager
from app.shared.excel import read_excel_safe


def process(df: pd.DataFrame, config: dict, storage_manager: StorageManager = None) -> pd.DataFrame:
    """
    Exclude records from dataframe based on mobile numbers in exclusion file
    
    Args:
        df: DataFrame to process
        config: Configuration dictionary with:
            - exclusion_file_id: File ID of exclusion file
            - mobile_column: Column name in main dataframe
            - exclusion_mobile_column: Column name in exclusion file (auto-detected if None)
        storage_manager: Storage manager instance
        
    Returns:
        DataFrame with excluded records removed
    """
    if df.empty:
        return df
    
    if storage_manager is None:
        return df
    
    exclusion_file_id = config.get('exclusion_file_id')
    mobile_column = config.get('mobile_column', 'mobile')
    exclusion_mobile_column = config.get('exclusion_mobile_column', None)
    
    if not exclusion_file_id or mobile_column not in df.columns:
        return df
    
    try:
        # Get exclusion file path
        exclusion_file_path = storage_manager.get_file_path(exclusion_file_id)
        if not exclusion_file_path:
            return df
        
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
        df = df[~df['_temp_mobile_clean'].isin(df_exclusion['_temp_mobile_clean'])]
        df = df.drop(columns=['_temp_mobile_clean'])
        
        return df
        
    except Exception as e:
        print(f"Error in exclude_by_mobile: {e}")
        return df

