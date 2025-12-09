"""
Processing feature models
"""
from pydantic import BaseModel
from typing import Optional, Any


class ProcessingRequest(BaseModel):
    """Request model for processing"""
    file_ids: list[str]
    output_format: str = "xlsx"
    
    # Processing options
    concatenate: bool = True
    find_duplicates: bool = False
    duplicate_group_by: Optional[list[str]] = None
    sort: bool = False
    sort_column: Optional[str] = None
    sort_ascending: bool = True
    convert_to_english: bool = False
    convert_to_persian: bool = False
    convert_columns: Optional[list[str]] = None
    remove_empty_rows: bool = False
    remove_empty_columns: bool = False
    filter: bool = False
    filter_rules: Optional[list[dict[str, Any]]] = None
    remove_columns: bool = False
    columns_to_remove: Optional[list[str]] = None
    rename_columns: bool = False
    rename_map: Optional[dict[str, str]] = None
    find_replace: bool = False
    find_replace_rules: Optional[list[dict[str, Any]]] = None
    convert_types: bool = False
    type_conversions: Optional[dict[str, str]] = None
    reorder_columns: bool = False
    column_order: Optional[list[str]] = None
    add_calculated_column: bool = False
    calculated_column: Optional[dict[str, Any]] = None
    split_data: bool = False
    split: Optional[dict[str, Any]] = None
    remove_unnamed_columns: bool = False
    remove_specific_columns: bool = False
    specific_columns_to_remove: Optional[list[str]] = None
    normalize_amount: bool = False
    amount_target_name: Optional[str] = None
    normalize_source_column: Optional[str] = None
    aggregate_by_amount: bool = False
    amount_column: Optional[str] = None
    amount_sum_name: Optional[str] = None
    amount_count_name: Optional[str] = None
    exclude_by_mobile: bool = False
    exclusion_file_id: Optional[str] = None
    mobile_column: str = "mobile"
    exclusion_mobile_column: Optional[str] = None


class ProcessingResponse(BaseModel):
    """Response model for processing"""
    success: bool
    filename: str
    rows: int
    columns: int
    format: Optional[str] = None
    files_count: Optional[int] = None
    message: str

