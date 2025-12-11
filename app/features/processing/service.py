"""
Processing service
"""
import pandas as pd
import zipfile
import uuid
from pathlib import Path
from app.shared.storage import StorageManager
from app.shared.excel import read_excel_safe
from app.features.processors.concatenate import process as concatenate_processor
from app.features.processing.pipeline import ProcessingPipeline


class ProcessingService:
    """Service for processing Excel files"""
    
    def __init__(self, storage_manager: StorageManager):
        self.storage_manager = storage_manager
        self.pipeline = ProcessingPipeline(storage_manager)
    
    def process_files(self, file_ids: list[str], options: dict) -> dict:
        """
        Process uploaded files based on selected options
        
        Args:
            file_ids: List of file IDs
            options: Processing options dictionary
            
        Returns:
            Dictionary with processing results
        """
        if not file_ids:
            raise ValueError("هیچ فایلی برای پردازش یافت نشد")
        
        # Get file paths
        file_paths = []
        for file_id in file_ids:
            file_path = self.storage_manager.get_file_path(file_id)
            if file_path:
                file_paths.append(file_path)
        
        if not file_paths:
            raise ValueError("فایل‌های یافت شده معتبر نیستند")
        
        # Step 1: Concatenate files if needed
        if options.get('concatenate', True) or len(file_paths) > 1:
            df = concatenate_processor(file_paths, {})
        else:
            df = read_excel_safe(file_paths[0])
        
        if df.empty:
            raise ValueError("نتیجه پردازش خالی است")
        
        # Handle exclusion file if provided
        exclusion_file_path = None
        if options.get('exclude_by_mobile') and options.get('exclusion_file_id'):
            exclusion_file_path = self.storage_manager.get_file_path(options.get('exclusion_file_id'))
            # exclusion_file_id is already in options
        
        # Build and execute pipeline
        pipeline = self.pipeline.build_pipeline(options)
        result = self.pipeline.execute_pipeline(df, pipeline)
        
        # Handle split data (returns list of DataFrames)
        if isinstance(result, list):
            if not result or all(df.empty for df in result):
                raise ValueError("نتیجه پردازش خالی است")
            
            # Create zip file with multiple outputs
            zip_filename = f"processed_{uuid.uuid4().hex[:8]}.zip"
            zip_path = self.storage_manager.get_output_file_path(zip_filename)
            
            with zipfile.ZipFile(zip_path, 'w') as zipf:
                for i, df_split in enumerate(result):
                    if not df_split.empty:
                        filename = f"split_{i+1}.xlsx"
                        file_path = self.storage_manager.output_folder / filename
                        df_split.to_excel(file_path, index=False, engine='openpyxl')
                        zipf.write(file_path, filename)
                        file_path.unlink()  # Remove temp file
            
            total_rows = sum(len(df) for df in result)
            
            # Delete input files after successful processing
            self._cleanup_input_files(file_paths, exclusion_file_path)
            
            return {
                "success": True,
                "filename": zip_filename,
                "rows": total_rows,
                "columns": len(result[0].columns) if result else 0,
                "files_count": len(result),
                "message": f"پردازش با موفقیت انجام شد. {len(result)} فایل ایجاد شد"
            }
        
        # Single file result
        if result.empty:
            raise ValueError("نتیجه پردازش خالی است")
        
        # Determine output format
        output_format = options.get('output_format', 'xlsx')
        output_id = uuid.uuid4().hex[:8]
        
        if output_format == 'csv':
            output_filename = f"processed_{output_id}.csv"
            output_path = self.storage_manager.get_output_file_path(output_filename)
            result.to_csv(output_path, index=False, encoding='utf-8-sig')
        else:
            output_filename = f"processed_{output_id}.xlsx"
            output_path = self.storage_manager.get_output_file_path(output_filename)
            result.to_excel(output_path, index=False, engine='openpyxl')
        
        # Delete input files after successful processing
        self._cleanup_input_files(file_paths, exclusion_file_path)
        
        return {
            "success": True,
            "filename": output_filename,
            "rows": len(result),
            "columns": len(result.columns),
            "format": output_format,
            "message": f"پردازش با موفقیت انجام شد. {len(result)} ردیف و {len(result.columns)} ستون"
        }
    
    def _cleanup_input_files(self, file_paths: list[Path], exclusion_file_path: Path = None):
        """
        Clean up input files after processing
        
        Args:
            file_paths: List of input file paths to delete
            exclusion_file_path: Optional exclusion file path to delete
        """
        # Delete input files
        for file_path in file_paths:
            try:
                if file_path and file_path.exists():
                    file_path.unlink()
            except Exception:
                # Ignore errors during deletion
                pass
        
        # Delete exclusion file if used
        if exclusion_file_path:
            try:
                if exclusion_file_path.exists():
                    exclusion_file_path.unlink()
            except Exception:
                # Ignore errors during deletion
                pass

