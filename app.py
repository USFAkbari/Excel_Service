"""
Flask web application for unified Excel processing service
"""
from flask import Flask, render_template, request, send_file, jsonify, session
import os
import uuid
from pathlib import Path
from werkzeug.utils import secure_filename
from processors import process_excel_files, get_statistics_summary
from utils import read_excel_safe, detect_columns
import pandas as pd
import zipfile
import io

app = Flask(__name__)
app.secret_key = os.urandom(24)
app.config['UPLOAD_FOLDER'] = Path('uploads')
app.config['OUTPUT_FOLDER'] = Path('output')
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size

# Create folders if they don't exist
app.config['UPLOAD_FOLDER'].mkdir(exist_ok=True)
app.config['OUTPUT_FOLDER'].mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {'xlsx', 'xls'}


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """Main page with Persian UI"""
    return render_template('index.html')


@app.route('/api/upload', methods=['POST'])
def upload_files():
    """Handle file upload and return column information"""
    if 'files' not in request.files:
        return jsonify({'error': 'هیچ فایلی ارسال نشده است'}), 400
    
    files = request.files.getlist('files')
    
    if not files or files[0].filename == '':
        return jsonify({'error': 'لطفا حداقل یک فایل انتخاب کنید'}), 400
    
    # Store uploaded files
    uploaded_paths = []
    session_id = str(uuid.uuid4())
    session['uploaded_files'] = []
    
    for file in files:
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            unique_filename = f"{session_id}_{filename}"
            filepath = app.config['UPLOAD_FOLDER'] / unique_filename
            file.save(filepath)
            uploaded_paths.append(filepath)
            session['uploaded_files'].append(str(filepath))
    
    if not uploaded_paths:
        return jsonify({'error': 'فایل‌های معتبری یافت نشد'}), 400
    
    # Read first file to get columns
    try:
        df = read_excel_safe(uploaded_paths[0])
        columns = df.columns.tolist()
        
        # Detect common columns
        detected = detect_columns(df)
        
        return jsonify({
            'success': True,
            'columns': columns,
            'detected_columns': {
                'name': detected['name'],
                'phone': detected['phone'],
                'count': detected['count']
            },
            'message': f'{len(uploaded_paths)} فایل با موفقیت آپلود شد'
        })
    except Exception as e:
        return jsonify({'error': f'خطا در خواندن فایل: {str(e)}'}), 500


@app.route('/api/upload-exclusion', methods=['POST'])
def upload_exclusion_file():
    """Handle exclusion file upload for mobile number exclusion"""
    if 'file' not in request.files:
        return jsonify({'error': 'هیچ فایلی ارسال نشده است'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'لطفا یک فایل انتخاب کنید'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        unique_filename = f"exclusion_{uuid.uuid4().hex[:8]}_{filename}"
        filepath = app.config['UPLOAD_FOLDER'] / unique_filename
        file.save(filepath)
        session['exclusion_file'] = str(filepath)
        
        # Read file to get columns
        try:
            df = read_excel_safe(filepath)
            columns = df.columns.tolist()
            
            # Detect mobile column
            mobile_col = None
            for col in columns:
                col_lower = str(col).lower()
                if 'mobile' in col_lower or 'موبایل' in str(col) or 'phone' in col_lower or 'تلفن' in str(col):
                    mobile_col = col
                    break
            
            return jsonify({
                'success': True,
                'columns': columns,
                'detected_mobile_column': mobile_col,
                'message': 'فایل استثنا با موفقیت آپلود شد'
            })
        except Exception as e:
            return jsonify({'error': f'خطا در خواندن فایل: {str(e)}'}), 500
    
    return jsonify({'error': 'فایل معتبری یافت نشد'}), 400


@app.route('/api/preview', methods=['POST'])
def preview_data():
    """Preview first N rows of uploaded data"""
    try:
        uploaded_files = session.get('uploaded_files', [])
        if not uploaded_files:
            return jsonify({'error': 'هیچ فایلی یافت نشد'}), 400
        
        # Read first file
        df = read_excel_safe(uploaded_files[0])
        rows = min(10, len(df))
        
        preview_data = df.head(rows).to_dict('records')
        columns = df.columns.tolist()
        
        return jsonify({
            'success': True,
            'preview': preview_data,
            'columns': columns,
            'total_rows': len(df),
            'preview_rows': rows
        })
    except Exception as e:
        return jsonify({'error': f'خطا در پیش‌نمایش: {str(e)}'}), 500


@app.route('/api/statistics', methods=['POST'])
def get_statistics():
    """Get statistics summary for numeric columns"""
    try:
        uploaded_files = session.get('uploaded_files', [])
        if not uploaded_files:
            return jsonify({'error': 'هیچ فایلی یافت نشد'}), 400
        
        # Read first file
        df = read_excel_safe(uploaded_files[0])
        data = request.get_json()
        columns = data.get('columns', None)
        
        stats = get_statistics_summary(df, columns)
        
        return jsonify({
            'success': True,
            'statistics': stats
        })
    except Exception as e:
        return jsonify({'error': f'خطا در محاسبه آمار: {str(e)}'}), 500


@app.route('/api/process', methods=['POST'])
def process_files():
    """Process uploaded files based on selected options"""
    try:
        # Get uploaded files from session
        uploaded_files = session.get('uploaded_files', [])
        
        if not uploaded_files:
            return jsonify({'error': 'هیچ فایلی برای پردازش یافت نشد'}), 400
        
        # Get processing options from request
        data = request.get_json()
        
        options = {
            'concatenate': data.get('concatenate', False),
            'find_duplicates': data.get('find_duplicates', False),
            'duplicate_group_by': data.get('duplicate_group_by', []),
            'sort': data.get('sort', False),
            'sort_column': data.get('sort_column', None),
            'sort_ascending': data.get('sort_ascending', True),
            'convert_to_english': data.get('convert_to_english', False),
            'convert_to_persian': data.get('convert_to_persian', False),
            'convert_columns': data.get('convert_columns', None),
            # New features
            'remove_empty_rows': data.get('remove_empty_rows', False),
            'remove_empty_columns': data.get('remove_empty_columns', False),
            'filter': data.get('filter', False),
            'filter_rules': data.get('filter_rules', []),
            'remove_columns': data.get('remove_columns', False),
            'columns_to_remove': data.get('columns_to_remove', []),
            'rename_columns': data.get('rename_columns', False),
            'rename_map': data.get('rename_map', {}),
            'find_replace': data.get('find_replace', False),
            'find_replace_rules': data.get('find_replace_rules', []),
            'convert_types': data.get('convert_types', False),
            'type_conversions': data.get('type_conversions', {}),
            'reorder_columns': data.get('reorder_columns', False),
            'column_order': data.get('column_order', []),
            'add_calculated_column': data.get('add_calculated_column', False),
            'calculated_column': data.get('calculated_column', {}),
            'split_data': data.get('split_data', False),
            'split': data.get('split', {}),
            # Data Mining 3 features
            'remove_unnamed_columns': data.get('remove_unnamed_columns', False),
            'remove_specific_columns': data.get('remove_specific_columns', False),
            'specific_columns_to_remove': data.get('specific_columns_to_remove', []),
            'normalize_amount': data.get('normalize_amount', False),
            'amount_target_name': data.get('amount_target_name', 'Amount'),
            'aggregate_by_amount': data.get('aggregate_by_amount', False),
            'amount_column': data.get('amount_column', 'Amount'),
            'amount_sum_name': data.get('amount_sum_name', 'Full-amount'),
            'amount_count_name': data.get('amount_count_name', 'Count-pay'),
            'exclude_by_mobile': data.get('exclude_by_mobile', False),
            'exclusion_file_path': data.get('exclusion_file_path', None),
            'mobile_column': data.get('mobile_column', 'mobile'),
            'exclusion_mobile_column': data.get('exclusion_mobile_column', None)
        }
        
        # Handle exclusion file if provided
        if options.get('exclude_by_mobile') and options.get('exclusion_file_path'):
            exclusion_file = session.get('exclusion_file')
            if exclusion_file:
                options['exclusion_file_path'] = exclusion_file
        
        # Process files
        result = process_excel_files(uploaded_files, options)
        
        # Handle split data (returns list of DataFrames)
        if isinstance(result, list):
            if not result or all(df.empty for df in result):
                return jsonify({'error': 'نتیجه پردازش خالی است'}), 400
            
            # Create zip file with multiple outputs
            zip_filename = f"processed_{uuid.uuid4().hex[:8]}.zip"
            zip_path = app.config['OUTPUT_FOLDER'] / zip_filename
            
            with zipfile.ZipFile(zip_path, 'w') as zipf:
                for i, df in enumerate(result):
                    if not df.empty:
                        filename = f"split_{i+1}.xlsx"
                        file_path = app.config['OUTPUT_FOLDER'] / filename
                        df.to_excel(file_path, index=False, engine='openpyxl')
                        zipf.write(file_path, filename)
                        file_path.unlink()  # Remove temp file
            
            session['output_file'] = zip_filename
            session['output_type'] = 'zip'
            total_rows = sum(len(df) for df in result)
            
            return jsonify({
                'success': True,
                'filename': zip_filename,
                'rows': total_rows,
                'columns': len(result[0].columns) if result else 0,
                'files_count': len(result),
                'message': f'پردازش با موفقیت انجام شد. {len(result)} فایل ایجاد شد'
            })
        
        # Single file result
        if result.empty:
            return jsonify({'error': 'نتیجه پردازش خالی است'}), 400
        
        # Determine output format
        output_format = data.get('output_format', 'xlsx')
        output_id = uuid.uuid4().hex[:8]
        
        if output_format == 'csv':
            output_filename = f"processed_{output_id}.csv"
            output_path = app.config['OUTPUT_FOLDER'] / output_filename
            result.to_csv(output_path, index=False, encoding='utf-8-sig')
            session['output_type'] = 'csv'
        else:
            output_filename = f"processed_{output_id}.xlsx"
            output_path = app.config['OUTPUT_FOLDER'] / output_filename
            result.to_excel(output_path, index=False, engine='openpyxl')
            session['output_type'] = 'xlsx'
        
        # Store output filename in session
        session['output_file'] = output_filename
        
        return jsonify({
            'success': True,
            'filename': output_filename,
            'rows': len(result),
            'columns': len(result.columns),
            'format': output_format,
            'message': f'پردازش با موفقیت انجام شد. {len(result)} ردیف و {len(result.columns)} ستون'
        })
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'خطا در پردازش: {str(e)}'}), 500


@app.route('/api/download/<filename>')
def download_file(filename):
    """Download processed file"""
    try:
        filepath = app.config['OUTPUT_FOLDER'] / secure_filename(filename)
        
        if not filepath.exists():
            return jsonify({'error': 'فایل یافت نشد'}), 404
        
        output_type = session.get('output_type', 'xlsx')
        
        if filename.endswith('.zip'):
            mimetype = 'application/zip'
            download_name = 'processed_result.zip'
        elif filename.endswith('.csv'):
            mimetype = 'text/csv'
            download_name = 'processed_result.csv'
        else:
            mimetype = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            download_name = 'processed_result.xlsx'
        
        return send_file(
            filepath,
            as_attachment=True,
            download_name=download_name,
            mimetype=mimetype
        )
    except Exception as e:
        return jsonify({'error': f'خطا در دانلود: {str(e)}'}), 500


@app.route('/api/cleanup', methods=['POST'])
def cleanup():
    """Clean up uploaded and output files"""
    try:
        # Clean uploaded files
        uploaded_files = session.get('uploaded_files', [])
        for filepath in uploaded_files:
            try:
                Path(filepath).unlink(missing_ok=True)
            except:
                pass
        
        # Clean output file
        output_file = session.get('output_file')
        if output_file:
            try:
                (app.config['OUTPUT_FOLDER'] / output_file).unlink(missing_ok=True)
            except:
                pass
        
        # Clean exclusion file
        exclusion_file = session.get('exclusion_file')
        if exclusion_file:
            try:
                Path(exclusion_file).unlink(missing_ok=True)
            except:
                pass
        
        session.clear()
        return jsonify({'success': True})
    except:
        return jsonify({'success': True})


if __name__ == '__main__':
    # Get port from environment variable or default to 5000
    port = int(os.environ.get('PORT', 5000))
    # Debug mode only in development
    debug = os.environ.get('FLASK_DEBUG', '0') == '1'
    app.run(debug=debug, host='0.0.0.0', port=port)
