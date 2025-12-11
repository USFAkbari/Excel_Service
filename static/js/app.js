/**
 * Main application entry point
 */
import { apiClient } from './api/client.js';
import { fileIdManager } from './utils/file-id-manager.js';
import { FileUploadFeature } from './features/file-upload/index.js';
import { PreviewFeature } from './features/preview/index.js';
import { StatisticsFeature } from './features/statistics/index.js';
import { ProcessingFeature } from './features/processing/index.js';
import { i18n } from './utils/i18n.js';
import { themeManager } from './utils/theme.js';

// Initialize features
const uploadFeature = new FileUploadFeature(apiClient, fileIdManager);
const previewFeature = new PreviewFeature(apiClient, fileIdManager);
const statisticsFeature = new StatisticsFeature(apiClient, fileIdManager);
const processingFeature = new ProcessingFeature(apiClient, fileIdManager);

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    // Setup theme toggle
    const themeToggle = document.getElementById('themeToggle');
    const themeToggleText = document.getElementById('themeToggleText');
    if (themeToggle && themeToggleText) {
        // Set initial theme button text
        themeToggleText.textContent = themeManager.getCurrentTheme() === 'dark' ? i18n.t('darkTheme') : i18n.t('lightTheme');
        
        themeToggle.addEventListener('click', () => {
            const newTheme = themeManager.toggleTheme();
            themeToggleText.textContent = newTheme === 'dark' ? i18n.t('darkTheme') : i18n.t('lightTheme');
        });
    }
    
    // Setup language toggle
    const languageToggle = document.getElementById('languageToggle');
    const languageToggleText = document.getElementById('languageToggleText');
    if (languageToggle && languageToggleText) {
        // Set initial language button text
        languageToggleText.textContent = i18n.getCurrentLanguage() === 'fa' ? i18n.t('persian') : i18n.t('english');
        
        languageToggle.addEventListener('click', () => {
            const newLang = i18n.toggleLanguage();
            languageToggleText.textContent = newLang === 'fa' ? i18n.t('persian') : i18n.t('english');
        });
    }
    
    // Initialize file upload
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');
    const fileList = document.getElementById('fileList');
    const uploadStatus = document.getElementById('uploadStatus');
    
    if (uploadArea && fileInput && fileList && uploadStatus) {
        uploadFeature.initialize(uploadArea, fileInput, fileList, uploadStatus);
    }
    
    // Setup preview button
    const previewBtn = document.getElementById('previewBtn');
    const previewContent = document.getElementById('previewContent');
    const previewSection = document.getElementById('previewSection');
    
    if (previewBtn && previewContent && previewSection) {
        previewBtn.addEventListener('click', () => {
            previewFeature.showPreview(previewContent, previewSection);
        });
    }
    
    // Setup statistics button
    const statisticsBtn = document.getElementById('statisticsBtn');
    const statisticsContent = document.getElementById('statisticsContent');
    const statisticsSection = document.getElementById('statisticsSection');
    
    if (statisticsBtn && statisticsContent && statisticsSection) {
        statisticsBtn.addEventListener('click', () => {
            statisticsFeature.showStatistics(statisticsContent, statisticsSection);
        });
    }
    
    // Setup process button
    const processBtn = document.getElementById('processBtn');
    const processStatus = document.getElementById('processStatus');
    const downloadSection = document.getElementById('downloadSection');
    const resultInfo = document.getElementById('resultInfo');
    const downloadLink = document.getElementById('downloadLink');
    
    if (processBtn && processStatus && downloadSection && resultInfo && downloadLink) {
        processBtn.addEventListener('click', () => {
            processingFeature.processFiles(processBtn, processStatus, downloadSection, resultInfo, downloadLink);
        });
    }
    
    // Setup exclusion file upload
    const exclusionFileInput = document.getElementById('exclusionFileInput');
    const exclusionUploadArea = document.getElementById('exclusionUploadArea');
    const exclusionUploadStatus = document.getElementById('exclusionUploadStatus');
    const exclusionFileInfo = document.getElementById('exclusionFileInfo');
    
    if (exclusionFileInput && exclusionUploadArea && exclusionUploadStatus && exclusionFileInfo) {
        exclusionUploadArea.addEventListener('click', () => exclusionFileInput.click());
        exclusionFileInput.addEventListener('change', async (e) => {
            const file = e.target.files[0];
            if (file) {
                const formData = new FormData();
                formData.append('file', file);
                const result = await uploadFeature.handler.uploadExclusionFile(file, exclusionUploadStatus, exclusionFileInfo);
            }
        });
    }
    
    // Setup checkbox toggles and other UI interactions
    setupUIControls();
});

function setupUIControls() {
    // Toggle conditional options based on checkbox states
    const checkboxOptions = {
        'findDuplicates': 'duplicateOptions',
        'sort': 'sortOptions',
        'filter': 'filterOptions',
        'removeColumns': 'removeColumnsOptions',
        'renameColumns': 'renameColumnsOptions',
        'findReplace': 'findReplaceOptions',
        'convertTypes': 'convertTypesOptions',
        'reorderColumns': 'reorderColumnsOptions',
        'addCalculatedColumn': 'calculatedColumnOptions',
        'splitData': 'splitDataOptions',
        'removeSpecificColumns': 'removeSpecificColumnsOptions',
        'normalizeAmount': 'normalizeAmountOptions',
        'aggregateByAmount': 'aggregateByAmountOptions',
        'excludeByMobile': 'excludeByMobileOptions'
    };
    
    // Setup checkbox toggles
    Object.entries(checkboxOptions).forEach(([checkboxId, optionsId]) => {
        const checkbox = document.getElementById(checkboxId);
        const optionsDiv = document.getElementById(optionsId);
        
        if (checkbox && optionsDiv) {
            checkbox.addEventListener('change', () => {
                optionsDiv.style.display = checkbox.checked ? 'block' : 'none';
            });
        }
    });
    
    // Populate column lists when files are uploaded
    // This will be called after successful file upload
    window.populateColumnLists = function(columns) {
        if (!columns || columns.length === 0) return;
        
        // Populate all select dropdowns
        const selectIds = [
            'sortColumn', 'splitColumn', 'normalizeSourceColumn', 'aggregateColumn'
        ];
        
        selectIds.forEach(selectId => {
            const select = document.getElementById(selectId);
            if (select) {
                // Clear existing options except first one
                const firstOption = select.querySelector('option[value=""]');
                select.innerHTML = '';
                if (firstOption) {
                    select.appendChild(firstOption);
                }
                
                // Add column options
                columns.forEach(col => {
                    const option = document.createElement('option');
                    option.value = col;
                    option.textContent = col;
                    select.appendChild(option);
                });
            }
        });
        
        // Populate checkbox groups
        const checkboxGroupIds = [
            'duplicateGroupBy', 'columnsToRemove', 'specificColumnsToRemove', 'calcColumns'
        ];
        
        checkboxGroupIds.forEach(groupId => {
            const group = document.getElementById(groupId);
            if (group) {
                group.innerHTML = '';
                columns.forEach(col => {
                    const label = document.createElement('label');
                    label.className = 'processing-options__checkbox-label';
                    label.innerHTML = `
                        <input type="checkbox" value="${col}">
                        <span class="processing-options__checkmark"></span>
                        <span class="processing-options__label-text">${col}</span>
                    `;
                    group.appendChild(label);
                });
            }
        });
    };
}

