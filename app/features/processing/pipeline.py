"""
Processing pipeline builder
"""
import pandas as pd
from typing import Callable
from app.features.processors import PROCESSOR_REGISTRY
from app.features.processors.empty_removal import process as empty_removal_processor
from app.features.processors.mobile_exclusion import process as mobile_exclusion_processor
from app.shared.storage import StorageManager


class ProcessingPipeline:
    """Builds and executes processing pipeline"""
    
    def __init__(self, storage_manager: StorageManager):
        self.storage_manager = storage_manager
    
    def build_pipeline(self, options: dict) -> list[tuple[str, Callable, dict]]:
        """
        Build processing pipeline from options
        
        Returns:
            List of (processor_name, processor_func, config) tuples
        """
        pipeline = []
        
        # Step 1: Remove Unnamed columns (early)
        if options.get('remove_unnamed_columns', False):
            pipeline.append(('remove_unnamed_columns', None, options))
        
        # Step 2: Remove specific columns (early)
        if options.get('remove_specific_columns', False):
            pipeline.append(('remove_specific_columns', None, options))
        
        # Step 3: Normalize amount column
        if options.get('normalize_amount', False):
            pipeline.append(('normalize_amount', PROCESSOR_REGISTRY.get('normalize_amount'), options))
        
        # Step 4: Remove empty rows/columns
        if options.get('remove_empty_rows', False) or options.get('remove_empty_columns', False):
            pipeline.append(('remove_empty', empty_removal_processor, options))
        
        # Step 5: Filter data
        if options.get('filter', False) and options.get('filter_rules'):
            pipeline.append(('filter', PROCESSOR_REGISTRY.get('filter'), options))
        
        # Step 6: Remove columns
        if options.get('remove_columns', False) and options.get('columns_to_remove'):
            pipeline.append(('remove_columns', PROCESSOR_REGISTRY.get('remove_columns'), options))
        
        # Step 7: Rename columns
        if options.get('rename_columns', False) and options.get('rename_map'):
            pipeline.append(('rename_columns', PROCESSOR_REGISTRY.get('rename_columns'), options))
        
        # Step 8: Find and replace
        if options.get('find_replace', False) and options.get('find_replace_rules'):
            pipeline.append(('find_replace', PROCESSOR_REGISTRY.get('find_replace'), options))
        
        # Step 9: Convert data types
        if options.get('convert_types', False) and options.get('type_conversions'):
            pipeline.append(('convert_types', PROCESSOR_REGISTRY.get('convert_types'), options))
        
        # Step 10: Reorder columns
        if options.get('reorder_columns', False) and options.get('column_order'):
            pipeline.append(('reorder_columns', PROCESSOR_REGISTRY.get('reorder_columns'), options))
        
        # Step 11: Add calculated column
        if options.get('add_calculated_column', False):
            pipeline.append(('add_calculated_column', PROCESSOR_REGISTRY.get('add_calculated_column'), options))
        
        # Step 12: Aggregate by amount
        if options.get('aggregate_by_amount', False):
            pipeline.append(('aggregate_by_amount', PROCESSOR_REGISTRY.get('aggregate_by_amount'), options))
        
        # Step 13: Exclude by mobile
        if options.get('exclude_by_mobile', False) and options.get('exclusion_file_id'):
            pipeline.append(('exclude_by_mobile', mobile_exclusion_processor, options))
        
        # Step 14: Find duplicates and merge
        if options.get('find_duplicates', False):
            pipeline.append(('find_duplicates', PROCESSOR_REGISTRY.get('find_duplicates'), options))
        
        # Step 15: Convert numbers
        if options.get('convert_to_english', False) or options.get('convert_to_persian', False):
            pipeline.append(('convert_numbers', PROCESSOR_REGISTRY.get('convert_to_english'), options))
        
        # Step 16: Sort
        if options.get('sort', False):
            pipeline.append(('sort', PROCESSOR_REGISTRY.get('sort'), options))
        
        return pipeline
    
    def execute_pipeline(
        self, 
        df: pd.DataFrame, 
        pipeline: list[tuple[str, Callable, dict]]
    ) -> pd.DataFrame | list[pd.DataFrame]:
        """
        Execute processing pipeline
        
        Args:
            df: Input DataFrame
            pipeline: List of (name, processor, config) tuples
            
        Returns:
            Processed DataFrame or list of DataFrames
        """
        result = df
        
        for name, processor, config in pipeline:
            if processor is None:
                # Handle special cases
                if name == 'remove_unnamed_columns':
                    from app.features.processors.column_removal import process as column_removal_processor
                    result = column_removal_processor(result, config)
                elif name == 'remove_specific_columns':
                    from app.features.processors.column_removal import process as column_removal_processor
                    result = column_removal_processor(result, config)
                continue
            
            # Special handling for mobile exclusion (needs storage_manager)
            if name == 'exclude_by_mobile':
                result = processor(result, config, self.storage_manager)
            else:
                result = processor(result, config)
            
            # Check if result is a list (from split_data)
            if isinstance(result, list):
                return result
        
        return result

