// Main JavaScript for Excel Processing UI

let uploadedFiles = [];
let availableColumns = [];
let detectedColumns = {};

// DOM Elements
const fileInput = document.getElementById('fileInput');
const uploadArea = document.getElementById('uploadArea');
const fileList = document.getElementById('fileList');
const uploadStatus = document.getElementById('uploadStatus');
const processBtn = document.getElementById('processBtn');
const processStatus = document.getElementById('processStatus');
const downloadSection = document.getElementById('downloadSection');
const downloadLink = document.getElementById('downloadLink');
const resultInfo = document.getElementById('resultInfo');
const previewBtn = document.getElementById('previewBtn');
const statisticsBtn = document.getElementById('statisticsBtn');
const previewSection = document.getElementById('previewSection');
const statisticsSection = document.getElementById('statisticsSection');

// All checkboxes
const allCheckboxes = {
    concatenate: document.getElementById('concatenate'),
    findDuplicates: document.getElementById('findDuplicates'),
    sort: document.getElementById('sort'),
    convertToEnglish: document.getElementById('convertToEnglish'),
    convertToPersian: document.getElementById('convertToPersian'),
    removeEmptyRows: document.getElementById('removeEmptyRows'),
    removeEmptyColumns: document.getElementById('removeEmptyColumns'),
    filter: document.getElementById('filter'),
    removeColumns: document.getElementById('removeColumns'),
    renameColumns: document.getElementById('renameColumns'),
    findReplace: document.getElementById('findReplace'),
    convertTypes: document.getElementById('convertTypes'),
    reorderColumns: document.getElementById('reorderColumns'),
    addCalculatedColumn: document.getElementById('addCalculatedColumn'),
    splitData: document.getElementById('splitData'),
    removeUnnamedColumns: document.getElementById('removeUnnamedColumns'),
    removeSpecificColumns: document.getElementById('removeSpecificColumns'),
    normalizeAmount: document.getElementById('normalizeAmount'),
    aggregateByAmount: document.getElementById('aggregateByAmount'),
    excludeByMobile: document.getElementById('excludeByMobile')
};

// Conditional options containers
const conditionalOptions = {
    duplicate: document.getElementById('duplicateOptions'),
    sort: document.getElementById('sortOptions'),
    filter: document.getElementById('filterOptions'),
    removeColumns: document.getElementById('removeColumnsOptions'),
    renameColumns: document.getElementById('renameColumnsOptions'),
    findReplace: document.getElementById('findReplaceOptions'),
    convertTypes: document.getElementById('convertTypesOptions'),
    reorderColumns: document.getElementById('reorderColumnsOptions'),
    calculatedColumn: document.getElementById('calculatedColumnOptions'),
    splitData: document.getElementById('splitDataOptions'),
    normalizeAmount: document.getElementById('normalizeAmountOptions'),
    aggregateByAmount: document.getElementById('aggregateByAmountOptions'),
    excludeByMobile: document.getElementById('excludeByMobileOptions')
};

// Initialize event listeners
document.addEventListener('DOMContentLoaded', function() {
    setupEventListeners();
});

function setupEventListeners() {
    // File input change
    fileInput.addEventListener('change', handleFileSelect);
    
    // Upload area click
    uploadArea.addEventListener('click', () => fileInput.click());
    
    // Drag and drop
    uploadArea.addEventListener('dragover', handleDragOver);
    uploadArea.addEventListener('dragleave', handleDragLeave);
    uploadArea.addEventListener('drop', handleDrop);
    
    // Checkbox changes
    allCheckboxes.findDuplicates.addEventListener('change', () => toggleOptions('duplicate'));
    allCheckboxes.sort.addEventListener('change', () => toggleOptions('sort'));
    allCheckboxes.filter.addEventListener('change', () => toggleOptions('filter'));
    allCheckboxes.removeColumns.addEventListener('change', () => toggleOptions('removeColumns'));
    allCheckboxes.renameColumns.addEventListener('change', () => toggleOptions('renameColumns'));
    allCheckboxes.findReplace.addEventListener('change', () => toggleOptions('findReplace'));
    allCheckboxes.convertTypes.addEventListener('change', () => toggleOptions('convertTypes'));
    allCheckboxes.reorderColumns.addEventListener('change', () => toggleOptions('reorderColumns'));
    allCheckboxes.addCalculatedColumn.addEventListener('change', () => toggleOptions('calculatedColumn'));
    allCheckboxes.splitData.addEventListener('change', () => {
        toggleOptions('splitData');
        updateSplitOptions();
    });
    allCheckboxes.normalizeAmount.addEventListener('change', () => toggleOptions('normalizeAmount'));
    allCheckboxes.aggregateByAmount.addEventListener('change', () => toggleOptions('aggregateByAmount'));
    allCheckboxes.excludeByMobile.addEventListener('change', () => toggleOptions('excludeByMobile'));
    
    // Exclusion file upload
    const exclusionFileInput = document.getElementById('exclusionFileInput');
    const exclusionUploadArea = document.getElementById('exclusionUploadArea');
    if (exclusionFileInput && exclusionUploadArea) {
        exclusionUploadArea.addEventListener('click', () => exclusionFileInput.click());
        exclusionFileInput.addEventListener('change', handleExclusionFileUpload);
    }
    
    allCheckboxes.convertToEnglish.addEventListener('change', () => {
        if (allCheckboxes.convertToEnglish.checked) {
            allCheckboxes.convertToPersian.checked = false;
        }
    });
    allCheckboxes.convertToPersian.addEventListener('change', () => {
        if (allCheckboxes.convertToPersian.checked) {
            allCheckboxes.convertToEnglish.checked = false;
        }
    });
    
    // Preview and Statistics buttons
    previewBtn.addEventListener('click', showPreview);
    statisticsBtn.addEventListener('click', showStatistics);
    
    // Dynamic buttons
    document.getElementById('addFilterRule')?.addEventListener('click', addFilterRule);
    document.getElementById('addRenameMapping')?.addEventListener('click', addRenameMapping);
    document.getElementById('addFindReplaceRule')?.addEventListener('click', addFindReplaceRule);
    document.getElementById('addTypeConversion')?.addEventListener('click', addTypeConversion);
    document.getElementById('resetColumnOrder')?.addEventListener('click', resetColumnOrder);
    document.getElementById('splitType')?.addEventListener('change', updateSplitOptions);
    
    // Process button
    processBtn.addEventListener('click', processFiles);
}

function toggleOptions(optionType) {
    const checkbox = allCheckboxes[optionType === 'duplicate' ? 'findDuplicates' : 
                                    optionType === 'sort' ? 'sort' :
                                    optionType === 'filter' ? 'filter' :
                                    optionType === 'removeColumns' ? 'removeColumns' :
                                    optionType === 'renameColumns' ? 'renameColumns' :
                                    optionType === 'findReplace' ? 'findReplace' :
                                    optionType === 'convertTypes' ? 'convertTypes' :
                                    optionType === 'reorderColumns' ? 'reorderColumns' :
                                    optionType === 'calculatedColumn' ? 'addCalculatedColumn' :
                                    'splitData'];
    const container = conditionalOptions[optionType];
    
    if (container) {
        container.style.display = checkbox.checked ? 'block' : 'none';
        
        if (checkbox.checked) {
            if (optionType === 'removeColumns') {
                populateRemoveColumns();
            } else if (optionType === 'reorderColumns') {
                populateColumnOrder();
            } else if (optionType === 'calculatedColumn') {
                populateCalcColumns();
            }
        }
    }
}

function handleDragOver(e) {
    e.preventDefault();
    uploadArea.classList.add('dragover');
}

function handleDragLeave(e) {
    e.preventDefault();
    uploadArea.classList.remove('dragover');
}

function handleDrop(e) {
    e.preventDefault();
    uploadArea.classList.remove('dragover');
    
    const files = Array.from(e.dataTransfer.files).filter(file => 
        file.name.endsWith('.xlsx') || file.name.endsWith('.xls')
    );
    
    if (files.length > 0) {
        handleFiles(files);
    }
}

function handleFileSelect(e) {
    const files = Array.from(e.target.files);
    if (files.length > 0) {
        handleFiles(files);
    }
}

function handleFiles(files) {
    uploadedFiles = files;
    displayFileList();
    uploadFiles();
}

function displayFileList() {
    fileList.innerHTML = '';
    uploadedFiles.forEach((file, index) => {
        const fileItem = document.createElement('div');
        fileItem.className = 'file-item';
        fileItem.innerHTML = `
            <span class="file-item-name">${file.name}</span>
            <span class="file-item-size">${formatFileSize(file.size)}</span>
        `;
        fileList.appendChild(fileItem);
    });
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

async function uploadFiles() {
    if (uploadedFiles.length === 0) {
        showStatus(uploadStatus, 'لطفا فایلی انتخاب کنید', 'error');
        return;
    }
    
    showStatus(uploadStatus, 'در حال آپلود فایل‌ها...', 'info');
    processBtn.disabled = true;
    previewBtn.disabled = true;
    statisticsBtn.disabled = true;
    
    const formData = new FormData();
    uploadedFiles.forEach(file => {
        formData.append('files', file);
    });
    
    try {
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok && data.success) {
            availableColumns = data.columns || [];
            detectedColumns = data.detected_columns || {};
            
            showStatus(uploadStatus, data.message, 'success');
            processBtn.disabled = false;
            previewBtn.disabled = false;
            statisticsBtn.disabled = false;
            
            // Populate all column dropdowns
            populateColumnDropdowns();
            populateDuplicateGroupBy();
        } else {
            showStatus(uploadStatus, data.error || 'خطا در آپلود فایل‌ها', 'error');
        }
    } catch (error) {
        showStatus(uploadStatus, 'خطا در ارتباط با سرور', 'error');
        console.error('Upload error:', error);
    }
}

function populateColumnDropdowns() {
    // Populate all select elements that need columns
    const selects = document.querySelectorAll('select[id$="Column"], select.filter-column, select.rename-old, select.fr-column, select.tc-column, select#splitColumn');
    selects.forEach(select => {
        const currentValue = select.value;
        select.innerHTML = '<option value="">-- انتخاب ستون --</option>';
        availableColumns.forEach(col => {
            const option = document.createElement('option');
            option.value = col;
            option.textContent = col;
            if (col === currentValue) option.selected = true;
            select.appendChild(option);
        });
    });
}

function populateDuplicateGroupBy() {
    const container = document.getElementById('duplicateGroupBy');
    if (!container) return;
    
    container.innerHTML = '';
    
    // Add detected columns first
    if (detectedColumns.name) {
        addColumnCheckbox(container, detectedColumns.name, true);
    }
    if (detectedColumns.phone) {
        addColumnCheckbox(container, detectedColumns.phone, true);
    }
    
    // Add other columns
    availableColumns.forEach(col => {
        if (col !== detectedColumns.name && col !== detectedColumns.phone) {
            addColumnCheckbox(container, col, false);
        }
    });
}

function populateRemoveColumns() {
    const container = document.getElementById('columnsToRemove');
    if (!container) return;
    
    container.innerHTML = '';
    availableColumns.forEach(col => {
        addColumnCheckbox(container, col, false);
    });
}

function populateColumnOrder() {
    const container = document.getElementById('columnOrder');
    if (!container) return;
    
    container.innerHTML = '';
    availableColumns.forEach((col, index) => {
        const item = document.createElement('div');
        item.className = 'sortable-item';
        item.draggable = true;
        item.dataset.column = col;
        item.style.cssText = 'padding: 10px; margin: 5px 0; background: white; border: 1px solid #ddd; border-radius: 6px; cursor: move;';
        item.textContent = `${index + 1}. ${col}`;
        
        item.addEventListener('dragstart', handleDragStart);
        item.addEventListener('dragover', handleDragOverItem);
        item.addEventListener('drop', handleDropItem);
        item.addEventListener('dragend', handleDragEnd);
        
        container.appendChild(item);
    });
}

let draggedElement = null;

function handleDragStart(e) {
    draggedElement = this;
    this.style.opacity = '0.5';
}

function handleDragOverItem(e) {
    e.preventDefault();
    if (this !== draggedElement) {
        const rect = this.getBoundingClientRect();
        const next = (e.clientY - rect.top) < (rect.height / 2) ? this : this.nextSibling;
        draggedElement.parentNode.insertBefore(draggedElement, next);
    }
}

function handleDropItem(e) {
    e.preventDefault();
}

function handleDragEnd(e) {
    this.style.opacity = '1';
    updateColumnOrderNumbers();
}

function updateColumnOrderNumbers() {
    const items = document.querySelectorAll('#columnOrder .sortable-item');
    items.forEach((item, index) => {
        const col = item.dataset.column;
        item.textContent = `${index + 1}. ${col}`;
    });
}

function resetColumnOrder() {
    populateColumnOrder();
}

function populateCalcColumns() {
    const container = document.getElementById('calcColumns');
    if (!container) return;
    
    container.innerHTML = '';
    availableColumns.forEach(col => {
        addColumnCheckbox(container, col, false);
    });
}

function addColumnCheckbox(container, columnName, checked) {
    const label = document.createElement('label');
    label.className = 'checkbox-label';
    const checkbox = document.createElement('input');
    checkbox.type = 'checkbox';
    checkbox.value = columnName;
    if (checked) checkbox.checked = true;
    
    const checkmark = document.createElement('span');
    checkmark.className = 'checkmark';
    
    const labelText = document.createElement('span');
    labelText.className = 'label-text';
    labelText.textContent = columnName;
    
    label.appendChild(checkbox);
    label.appendChild(checkmark);
    label.appendChild(labelText);
    container.appendChild(label);
}

function addFilterRule() {
    const container = document.getElementById('filterRules');
    const template = document.getElementById('filterRuleTemplate');
    const rule = template.content.cloneNode(true);
    
    const select = rule.querySelector('.filter-column');
    availableColumns.forEach(col => {
        const option = document.createElement('option');
        option.value = col;
        option.textContent = col;
        select.appendChild(option);
    });
    
    rule.querySelector('.remove-filter-rule').addEventListener('click', function() {
        this.closest('.filter-rule').remove();
    });
    
    container.appendChild(rule);
}

function addRenameMapping() {
    const container = document.getElementById('renameMappings');
    const template = document.getElementById('renameMappingTemplate');
    const mapping = template.content.cloneNode(true);
    
    const select = mapping.querySelector('.rename-old');
    availableColumns.forEach(col => {
        const option = document.createElement('option');
        option.value = col;
        option.textContent = col;
        select.appendChild(option);
    });
    
    mapping.querySelector('.remove-rename').addEventListener('click', function() {
        this.closest('.rename-mapping').remove();
    });
    
    container.appendChild(mapping);
}

function addFindReplaceRule() {
    const container = document.getElementById('findReplaceRules');
    const template = document.getElementById('findReplaceRuleTemplate');
    const rule = template.content.cloneNode(true);
    
    const select = rule.querySelector('.fr-column');
    availableColumns.forEach(col => {
        const option = document.createElement('option');
        option.value = col;
        option.textContent = col;
        select.appendChild(option);
    });
    
    rule.querySelector('.remove-fr').addEventListener('click', function() {
        this.closest('.find-replace-rule').remove();
    });
    
    container.appendChild(rule);
}

function addTypeConversion() {
    const container = document.getElementById('typeConversions');
    const template = document.getElementById('typeConversionTemplate');
    const conversion = template.content.cloneNode(true);
    
    const select = conversion.querySelector('.tc-column');
    availableColumns.forEach(col => {
        const option = document.createElement('option');
        option.value = col;
        option.textContent = col;
        select.appendChild(option);
    });
    
    conversion.querySelector('.remove-tc').addEventListener('click', function() {
        this.closest('.type-conversion').remove();
    });
    
    container.appendChild(conversion);
}

function updateSplitOptions() {
    const splitType = document.getElementById('splitType').value;
    const rowCountGroup = document.getElementById('splitRowCountGroup');
    const columnGroup = document.getElementById('splitColumnGroup');
    
    if (splitType === 'by_row_count') {
        rowCountGroup.style.display = 'block';
        columnGroup.style.display = 'none';
    } else {
        rowCountGroup.style.display = 'none';
        columnGroup.style.display = 'block';
    }
}

async function showPreview() {
    try {
        const response = await fetch('/api/preview', { method: 'POST' });
        const data = await response.json();
        
        if (data.success) {
            const container = document.getElementById('previewContent');
            container.innerHTML = '';
            
            // Create table
            const table = document.createElement('table');
            table.style.cssText = 'width: 100%; border-collapse: collapse; margin-top: 10px;';
            
            // Header
            const thead = document.createElement('thead');
            const headerRow = document.createElement('tr');
            data.columns.forEach(col => {
                const th = document.createElement('th');
                th.textContent = col;
                th.style.cssText = 'padding: 10px; border: 1px solid #ddd; background: #f5f5f5; text-align: right;';
                headerRow.appendChild(th);
            });
            thead.appendChild(headerRow);
            table.appendChild(thead);
            
            // Body
            const tbody = document.createElement('tbody');
            data.preview.forEach(row => {
                const tr = document.createElement('tr');
                data.columns.forEach(col => {
                    const td = document.createElement('td');
                    td.textContent = row[col] || '';
                    td.style.cssText = 'padding: 8px; border: 1px solid #ddd; text-align: right;';
                    tr.appendChild(td);
                });
                tbody.appendChild(tr);
            });
            table.appendChild(tbody);
            
            container.appendChild(table);
            container.innerHTML += `<p style="margin-top: 10px; color: #666;">نمایش ${data.preview_rows} از ${data.total_rows} ردیف</p>`;
            
            previewSection.style.display = 'block';
            previewSection.scrollIntoView({ behavior: 'smooth' });
        }
    } catch (error) {
        console.error('Preview error:', error);
    }
}

async function showStatistics() {
    try {
        const response = await fetch('/api/statistics', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ columns: null })
        });
        const data = await response.json();
        
        if (data.success) {
            const container = document.getElementById('statisticsContent');
            container.innerHTML = '';
            
            Object.keys(data.statistics).forEach(col => {
                const stats = data.statistics[col];
                const card = document.createElement('div');
                card.style.cssText = 'background: white; padding: 15px; margin: 10px 0; border-radius: 6px; border: 1px solid #ddd;';
                card.innerHTML = `
                    <h4 style="margin-bottom: 10px; color: #667eea;">${col}</h4>
                    <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px;">
                        <div><strong>تعداد:</strong> ${stats.count}</div>
                        <div><strong>جمع:</strong> ${stats.sum?.toFixed(2) || 'N/A'}</div>
                        <div><strong>میانگین:</strong> ${stats.mean?.toFixed(2) || 'N/A'}</div>
                        <div><strong>کمینه:</strong> ${stats.min?.toFixed(2) || 'N/A'}</div>
                        <div><strong>بیشینه:</strong> ${stats.max?.toFixed(2) || 'N/A'}</div>
                        <div><strong>انحراف معیار:</strong> ${stats.std?.toFixed(2) || 'N/A'}</div>
                    </div>
                `;
                container.appendChild(card);
            });
            
            statisticsSection.style.display = 'block';
            statisticsSection.scrollIntoView({ behavior: 'smooth' });
        }
    } catch (error) {
        console.error('Statistics error:', error);
    }
}

async function processFiles() {
    if (uploadedFiles.length === 0) {
        showStatus(processStatus, 'لطفا ابتدا فایل‌ها را آپلود کنید', 'error');
        return;
    }
    
    // Validate sort options
    if (allCheckboxes.sort.checked && !document.getElementById('sortColumn').value) {
        showStatus(processStatus, 'لطفا ستون مرتب‌سازی را انتخاب کنید', 'error');
        return;
    }
    
    showStatus(processStatus, 'در حال پردازش...', 'info');
    processBtn.disabled = true;
    processBtn.innerHTML = 'در حال پردازش... <span class="loading"></span>';
    
    // Collect all options
    const options = {
        concatenate: allCheckboxes.concatenate.checked,
        find_duplicates: allCheckboxes.findDuplicates.checked,
        duplicate_group_by: Array.from(document.querySelectorAll('#duplicateGroupBy input[type="checkbox"]:checked')).map(cb => cb.value),
        sort: allCheckboxes.sort.checked,
        sort_column: document.getElementById('sortColumn').value,
        sort_ascending: document.getElementById('sortDirection').value === 'asc',
        convert_to_english: allCheckboxes.convertToEnglish.checked,
        convert_to_persian: allCheckboxes.convertToPersian.checked,
        convert_columns: null,
        remove_empty_rows: allCheckboxes.removeEmptyRows.checked,
        remove_empty_columns: allCheckboxes.removeEmptyColumns.checked,
        filter: allCheckboxes.filter.checked,
        filter_rules: collectFilterRules(),
        remove_columns: allCheckboxes.removeColumns.checked,
        columns_to_remove: Array.from(document.querySelectorAll('#columnsToRemove input[type="checkbox"]:checked')).map(cb => cb.value),
        rename_columns: allCheckboxes.renameColumns.checked,
        rename_map: collectRenameMappings(),
        find_replace: allCheckboxes.findReplace.checked,
        find_replace_rules: collectFindReplaceRules(),
        convert_types: allCheckboxes.convertTypes.checked,
        type_conversions: collectTypeConversions(),
        reorder_columns: allCheckboxes.reorderColumns.checked,
        column_order: collectColumnOrder(),
        add_calculated_column: allCheckboxes.addCalculatedColumn.checked,
        calculated_column: collectCalculatedColumn(),
        split_data: allCheckboxes.splitData.checked,
        split: collectSplitOptions(),
        // Data Mining 3 features
        remove_unnamed_columns: allCheckboxes.removeUnnamedColumns.checked,
        remove_specific_columns: allCheckboxes.removeSpecificColumns.checked,
        specific_columns_to_remove: ['date', 'datetime', 'success', 'source'],
        normalize_amount: allCheckboxes.normalizeAmount.checked,
        amount_target_name: document.getElementById('amountTargetName')?.value || 'Amount',
        aggregate_by_amount: allCheckboxes.aggregateByAmount.checked,
        amount_column: document.getElementById('amountColumn')?.value || 'Amount',
        amount_sum_name: document.getElementById('amountSumName')?.value || 'Full-amount',
        amount_count_name: document.getElementById('amountCountName')?.value || 'Count-pay',
        exclude_by_mobile: allCheckboxes.excludeByMobile.checked,
        mobile_column: document.getElementById('mobileColumn')?.value || 'mobile',
        output_format: document.getElementById('outputFormat').value
    };
    
    try {
        const response = await fetch('/api/process', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(options)
        });
        
        const data = await response.json();
        
        if (response.ok && data.success) {
            showStatus(processStatus, data.message, 'success');
            
            // Show download section
            downloadSection.style.display = 'block';
            resultInfo.textContent = `تعداد ردیف‌ها: ${data.rows} | تعداد ستون‌ها: ${data.columns}${data.files_count ? ` | تعداد فایل‌ها: ${data.files_count}` : ''}`;
            downloadLink.href = `/api/download/${data.filename}`;
            
            downloadSection.scrollIntoView({ behavior: 'smooth' });
        } else {
            showStatus(processStatus, data.error || 'خطا در پردازش فایل‌ها', 'error');
        }
    } catch (error) {
        showStatus(processStatus, 'خطا در ارتباط با سرور', 'error');
        console.error('Process error:', error);
    } finally {
        processBtn.disabled = false;
        processBtn.innerHTML = 'پردازش فایل‌ها';
    }
}

function collectFilterRules() {
    const rules = [];
    document.querySelectorAll('.filter-rule').forEach(rule => {
        rules.push({
            column: rule.querySelector('.filter-column').value,
            operator: rule.querySelector('.filter-operator').value,
            value: rule.querySelector('.filter-value').value
        });
    });
    return rules;
}

function collectRenameMappings() {
    const mappings = {};
    document.querySelectorAll('.rename-mapping').forEach(mapping => {
        const oldName = mapping.querySelector('.rename-old').value;
        const newName = mapping.querySelector('.rename-new').value;
        if (oldName && newName) {
            mappings[oldName] = newName;
        }
    });
    return mappings;
}

function collectFindReplaceRules() {
    const rules = [];
    document.querySelectorAll('.find-replace-rule').forEach(rule => {
        rules.push({
            column: rule.querySelector('.fr-column').value,
            find: rule.querySelector('.fr-find').value,
            replace: rule.querySelector('.fr-replace').value
        });
    });
    return rules;
}

function collectTypeConversions() {
    const conversions = {};
    document.querySelectorAll('.type-conversion').forEach(conversion => {
        const column = conversion.querySelector('.tc-column').value;
        const type = conversion.querySelector('.tc-type').value;
        if (column && type) {
            conversions[column] = type;
        }
    });
    return conversions;
}

function collectColumnOrder() {
    const order = [];
    document.querySelectorAll('#columnOrder .sortable-item').forEach(item => {
        order.push(item.dataset.column);
    });
    return order;
}

function collectCalculatedColumn() {
    if (!allCheckboxes.addCalculatedColumn.checked) return {};
    
    const columns = Array.from(document.querySelectorAll('#calcColumns input[type="checkbox"]:checked')).map(cb => cb.value);
    return {
        column_name: document.getElementById('calcColumnName').value,
        formula_type: document.getElementById('calcFormulaType').value,
        columns: columns
    };
}

function collectSplitOptions() {
    if (!allCheckboxes.splitData.checked) return {};
    
    const splitType = document.getElementById('splitType').value;
    const options = { split_type: splitType };
    
    if (splitType === 'by_row_count') {
        options.max_rows_per_file = parseInt(document.getElementById('maxRowsPerFile').value);
    } else {
        options.split_column = document.getElementById('splitColumn').value;
    }
    
    return options;
}

async function handleExclusionFileUpload(e) {
    const file = e.target.files[0];
    if (!file) return;
    
    const formData = new FormData();
    formData.append('file', file);
    
    const statusEl = document.getElementById('exclusionUploadStatus');
    const infoEl = document.getElementById('exclusionFileInfo');
    
    showStatus(statusEl, 'در حال آپلود فایل استثنا...', 'info');
    
    try {
        const response = await fetch('/api/upload-exclusion', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok && data.success) {
            showStatus(statusEl, data.message, 'success');
            infoEl.innerHTML = `
                <div class="file-item">
                    <span class="file-item-name">${file.name}</span>
                    <span class="file-item-size">${formatFileSize(file.size)}</span>
                </div>
            `;
            if (data.detected_mobile_column) {
                infoEl.innerHTML += `<p style="margin-top: 10px; color: #666;">ستون موبایل شناسایی شده: ${data.detected_mobile_column}</p>`;
            }
        } else {
            showStatus(statusEl, data.error || 'خطا در آپلود فایل', 'error');
        }
    } catch (error) {
        showStatus(statusEl, 'خطا در ارتباط با سرور', 'error');
        console.error('Exclusion upload error:', error);
    }
}

function showStatus(element, message, type) {
    element.textContent = message;
    element.className = `status-message ${type}`;
    
    if (type === 'success' || type === 'error') {
        setTimeout(() => {
            element.style.display = 'none';
        }, 5000);
    }
}
