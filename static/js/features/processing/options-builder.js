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
            duplicate_group_by: this.getDuplicateGroupBy(),
            sort: allCheckboxes.sort?.checked ?? false,
            sort_column: document.getElementById('sortColumn')?.value,
            sort_ascending: document.getElementById('sortDirection')?.value === 'asc',
            convert_to_english: allCheckboxes.convertToEnglish?.checked ?? false,
            convert_to_persian: allCheckboxes.convertToPersian?.checked ?? false,
            convert_columns: null,
            remove_empty_rows: allCheckboxes.removeEmptyRows?.checked ?? false,
            remove_empty_columns: allCheckboxes.removeEmptyColumns?.checked ?? false,
            filter: allCheckboxes.filter?.checked ?? false,
            filter_rules: this.collectFilterRules(),
            remove_columns: allCheckboxes.removeColumns?.checked ?? false,
            columns_to_remove: this.getCheckedValues('#columnsToRemove input[type="checkbox"]:checked'),
            rename_columns: allCheckboxes.renameColumns?.checked ?? false,
            rename_map: this.collectRenameMappings(),
            find_replace: allCheckboxes.findReplace?.checked ?? false,
            find_replace_rules: this.collectFindReplaceRules(),
            convert_types: allCheckboxes.convertTypes?.checked ?? false,
            type_conversions: this.collectTypeConversions(),
            reorder_columns: allCheckboxes.reorderColumns?.checked ?? false,
            column_order: this.collectColumnOrder(),
            add_calculated_column: allCheckboxes.addCalculatedColumn?.checked ?? false,
            calculated_column: this.collectCalculatedColumn(),
            split_data: allCheckboxes.splitData?.checked ?? false,
            split: this.collectSplitOptions(),
            remove_unnamed_columns: allCheckboxes.removeUnnamedColumns?.checked ?? false,
            remove_specific_columns: allCheckboxes.removeSpecificColumns?.checked ?? false,
            specific_columns_to_remove: this.collectSpecificColumnsToRemove(),
            normalize_amount: allCheckboxes.normalizeAmount?.checked ?? false,
            amount_target_name: this.collectNormalizeColumn()?.target_name,
            normalize_source_column: this.collectNormalizeColumn()?.source_column,
            aggregate_by_amount: allCheckboxes.aggregateByAmount?.checked ?? false,
            amount_column: this.collectAggregateColumn()?.column,
            amount_sum_name: this.collectAggregateColumn()?.sum_name,
            amount_count_name: this.collectAggregateColumn()?.count_name,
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
        if (!allCheckboxes.addCalculatedColumn?.checked) return {};
        
        const columns = this.getCheckedValues('#calcColumns input[type="checkbox"]:checked');
        return {
            column_name: document.getElementById('calcColumnName')?.value,
            formula_type: document.getElementById('calcFormulaType')?.value,
            columns: columns
        };
    }
    
    collectSplitOptions() {
        const allCheckboxes = this.getAllCheckboxes();
        if (!allCheckboxes.splitData?.checked) return {};
        
        const splitType = document.getElementById('splitType')?.value;
        const options = { split_type: splitType };
        
        if (splitType === 'by_row_count') {
            options.max_rows_per_file = parseInt(document.getElementById('maxRowsPerFile')?.value || '1000');
        } else {
            options.split_column = document.getElementById('splitColumn')?.value;
        }
        
        return options;
    }
    
    collectSpecificColumnsToRemove() {
        return this.getCheckedValues('#specificColumnsToRemove input[type="checkbox"]:checked');
    }
    
    collectNormalizeColumn() {
        const allCheckboxes = this.getAllCheckboxes();
        if (!allCheckboxes.normalizeAmount?.checked) return {};
        
        return {
            source_column: document.getElementById('normalizeSourceColumn')?.value,
            target_name: document.getElementById('normalizeTargetName')?.value
        };
    }
    
    collectAggregateColumn() {
        const allCheckboxes = this.getAllCheckboxes();
        if (!allCheckboxes.aggregateByAmount?.checked) return {};
        
        return {
            column: document.getElementById('aggregateColumn')?.value,
            sum_name: document.getElementById('aggregateSumName')?.value,
            count_name: document.getElementById('aggregateCountName')?.value
        };
    }
}

