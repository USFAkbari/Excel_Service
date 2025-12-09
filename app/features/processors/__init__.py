"""
Processor registry
"""
from typing import Dict, Callable
import pandas as pd
from .concatenate import process as concatenate_processor
from .duplicate_detection import process as duplicate_processor
from .sorting import process as sorting_processor
from .number_conversion import process as number_conversion_processor
from .filtering import process as filtering_processor
from .column_removal import process as column_removal_processor
from .column_rename import process as column_rename_processor
from .column_reorder import process as column_reorder_processor
from .find_replace import process as find_replace_processor
from .type_conversion import process as type_conversion_processor
from .calculated_column import process as calculated_column_processor
from .data_splitting import process as data_splitting_processor
from .amount_normalization import process as amount_normalization_processor
from .aggregation import process as aggregation_processor
from .mobile_exclusion import process as mobile_exclusion_processor
from .statistics import get_statistics_summary


# Processor registry
PROCESSOR_REGISTRY: Dict[str, Callable[[pd.DataFrame, dict], pd.DataFrame]] = {
    'concatenate': concatenate_processor,
    'find_duplicates': duplicate_processor,
    'sort': sorting_processor,
    'convert_to_english': number_conversion_processor,
    'convert_to_persian': number_conversion_processor,
    'filter': filtering_processor,
    'remove_columns': column_removal_processor,
    'rename_columns': column_rename_processor,
    'reorder_columns': column_reorder_processor,
    'find_replace': find_replace_processor,
    'convert_types': type_conversion_processor,
    'add_calculated_column': calculated_column_processor,
    'split_data': data_splitting_processor,
    'normalize_amount': amount_normalization_processor,
    'aggregate_by_amount': aggregation_processor,
    'exclude_by_mobile': mobile_exclusion_processor,
}

__all__ = ['PROCESSOR_REGISTRY', 'get_statistics_summary']

