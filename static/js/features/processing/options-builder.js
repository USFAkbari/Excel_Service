/**
 * Processing options builder
 */
export class ProcessingOptionsBuilder {
    buildOptions() {
        const allCheckboxes = this.getAllCheckboxes();
        
        return {
            output_format: document.getElementById('outputFormat')?.value || 'xlsx',
            concatenate: allCheckboxes.concatenate?.checked ?? true,
            find_duplicates: allCheckboxes.findDuplicates?.checked ?? false,
            duplicate_group_by: this.getDuplicateGroupBy().length > 0 ? this.getDuplicateGroupBy() : null,
            sort: allCheckboxes.sort?.checked ?? false,
            sort_column: document.getElementById('sortColumn')?.value,
            sort_ascending: document.getElementById('sortDirection')?.value === 'asc',
            convert_to_english: allCheckboxes.convertToEnglish?.checked ?? false,
            convert_to_persian: allCheckboxes.convertToPersian?.checked ?? false,
            convert_columns: null,
            remove_empty_rows: allCheckboxes.removeEmptyRows?.checked ?? false,
            remove_empty_columns: allCheckboxes.removeEmptyColumns?.checked ?? false,
            filter: allCheckboxes.filter?.checked ?? false,
            filter_rules: this.collectFilterRules().length > 0 ? this.collectFilterRules() : null,
            remove_columns: allCheckboxes.removeColumns?.checked ?? false,
            columns_to_remove: this.getCheckedValues('#columnsToRemove input[type="checkbox"]:checked').length > 0 ? this.getCheckedValues('#columnsToRemove input[type="checkbox"]:checked') : null,
            rename_columns: allCheckboxes.renameColumns?.checked ?? false,
            rename_map: Object.keys(this.collectRenameMappings()).length > 0 ? this.collectRenameMappings() : null,
            find_replace: allCheckboxes.findReplace?.checked ?? false,
            find_replace_rules: this.collectFindReplaceRules().length > 0 ? this.collectFindReplaceRules() : null,
            convert_types: allCheckboxes.convertTypes?.checked ?? false,
            type_conversions: Object.keys(this.collectTypeConversions()).length > 0 ? this.collectTypeConversions() : null,
            reorder_columns: allCheckboxes.reorderColumns?.checked ?? false,
            column_order: this.collectColumnOrder().length > 0 ? this.collectColumnOrder() : null,
            add_calculated_column: allCheckboxes.addCalculatedColumn?.checked ?? false,
            calculated_column: this.collectCalculatedColumn(),
            split_data: allCheckboxes.splitData?.checked ?? false,
            split: this.collectSplitOptions(),
            remove_unnamed_columns: allCheckboxes.removeUnnamedColumns?.checked ?? false,
            remove_specific_columns: allCheckboxes.removeSpecificColumns?.checked ?? false,
            specific_columns_to_remove: this.collectSpecificColumnsToRemove().length > 0 ? this.collectSpecificColumnsToRemove() : null,
            normalize_amount: allCheckboxes.normalizeAmount?.checked ?? false,
            amount_target_name: this.collectNormalizeColumn()?.target_name || null,
            normalize_source_column: this.collectNormalizeColumn()?.source_column || null,
            aggregate_by_amount: allCheckboxes.aggregateByAmount?.checked ?? false,
            amount_column: this.collectAggregateColumn()?.column || null,
            amount_sum_name: this.collectAggregateColumn()?.sum_name || null,
            amount_count_name: this.collectAggregateColumn()?.count_name || null,
            exclude_by_mobile: allCheckboxes.excludeByMobile?.checked ?? false,
            mobile_column: document.getElementById('mobileColumn')?.value || 'mobile',
            exclusion_mobile_column: null
        };
    }
    
    getAllCheckboxes() {
        return {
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
    }
    
    getDuplicateGroupBy() {
        return Array.from(document.querySelectorAll('#duplicateGroupBy input[type="checkbox"]:checked'))
            .map(cb => cb.value);
    }
    
    getCheckedValues(selector) {
        return Array.from(document.querySelectorAll(selector))
            .map(cb => cb.value);
    }
    
    collectFilterRules() {
        const rules = [];
        document.querySelectorAll('.filter-rule').forEach(rule => {
            rules.push({
                column: rule.querySelector('.filter-column')?.value,
                operator: rule.querySelector('.filter-operator')?.value,
                value: rule.querySelector('.filter-value')?.value
            });
        });
        return rules;
    }
    
    collectRenameMappings() {
        const mappings = {};
        document.querySelectorAll('.rename-mapping').forEach(mapping => {
            const oldName = mapping.querySelector('.rename-old')?.value;
            const newName = mapping.querySelector('.rename-new')?.value;
            if (oldName && newName) {
                mappings[oldName] = newName;
            }
        });
        return mappings;
    }
    
    collectFindReplaceRules() {
        const rules = [];
        document.querySelectorAll('.find-replace-rule').forEach(rule => {
            rules.push({
                column: rule.querySelector('.fr-column')?.value,
                find: rule.querySelector('.fr-find')?.value,
                replace: rule.querySelector('.fr-replace')?.value
            });
        });
        return rules;
    }
    
    collectTypeConversions() {
        const conversions = {};
        document.querySelectorAll('.type-conversion').forEach(conversion => {
            const column = conversion.querySelector('.tc-column')?.value;
            const type = conversion.querySelector('.tc-type')?.value;
            if (column && type) {
                conversions[column] = type;
            }
        });
        return conversions;
    }
    
    collectColumnOrder() {
        const order = [];
        document.querySelectorAll('#columnOrder .processing-options__sortable-item').forEach(item => {
            order.push(item.dataset.column);
        });
        return order;
    }
    
    collectCalculatedColumn() {
        const allCheckboxes = this.getAllCheckboxes();
        if (!allCheckboxes.addCalculatedColumn?.checked) return null;
        
        const columns = this.getCheckedValues('#calcColumns input[type="checkbox"]:checked');
        const columnName = document.getElementById('calcColumnName')?.value;
        const formulaType = document.getElementById('calcFormulaType')?.value;
        
        if (!columnName || !formulaType || columns.length === 0) return null;
        
        return {
            column_name: columnName,
            formula_type: formulaType,
            columns: columns
        };
    }
    
    collectSplitOptions() {
        const allCheckboxes = this.getAllCheckboxes();
        if (!allCheckboxes.splitData?.checked) return null;
        
        const splitType = document.getElementById('splitType')?.value;
        if (!splitType) return null;
        
        const options = { split_type: splitType };
        
        if (splitType === 'by_row_count') {
            options.max_rows_per_file = parseInt(document.getElementById('maxRowsPerFile')?.value || '1000');
        } else {
            const splitColumn = document.getElementById('splitColumn')?.value;
            if (!splitColumn) return null;
            options.split_column = splitColumn;
        }
        
        return options;
    }
    
    collectSpecificColumnsToRemove() {
        return this.getCheckedValues('#specificColumnsToRemove input[type="checkbox"]:checked');
    }
    
    collectNormalizeColumn() {
        const allCheckboxes = this.getAllCheckboxes();
        if (!allCheckboxes.normalizeAmount?.checked) return null;
        
        const sourceColumn = document.getElementById('normalizeSourceColumn')?.value;
        const targetName = document.getElementById('normalizeTargetName')?.value;
        
        if (!sourceColumn || !targetName) return null;
        
        return {
            source_column: sourceColumn,
            target_name: targetName
        };
    }
    
    collectAggregateColumn() {
        const allCheckboxes = this.getAllCheckboxes();
        if (!allCheckboxes.aggregateByAmount?.checked) return null;
        
        const column = document.getElementById('aggregateColumn')?.value;
        const sumName = document.getElementById('aggregateSumName')?.value;
        const countName = document.getElementById('aggregateCountName')?.value;
        
        if (!column || !sumName || !countName) return null;
        
        return {
            column: column,
            sum_name: sumName,
            count_name: countName
        };
    }
}

