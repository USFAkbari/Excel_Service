/**
 * Processing feature module
 */
import { apiClient } from '../../api/client.js';
import { API_ENDPOINTS } from '../../api/endpoints.js';
import { fileIdManager } from '../../utils/file-id-manager.js';
import { showStatus } from '../../utils/error-handler.js';
import { ProcessingOptionsBuilder } from './options-builder.js';

export class ProcessingFeature {
    constructor(apiClient, fileIdManager) {
        this.apiClient = apiClient;
        this.fileIdManager = fileIdManager;
        this.optionsBuilder = new ProcessingOptionsBuilder();
    }
    
    async processFiles(processBtn, processStatus, downloadSection, resultInfo, downloadLink) {
        const fileIds = this.fileIdManager.getFileIds();
        if (fileIds.length === 0) {
            showStatus(processStatus, 'لطفا ابتدا فایل‌ها را آپلود کنید', 'error');
            return;
        }
        
        showStatus(processStatus, 'در حال پردازش...', 'info');
        processBtn.disabled = true;
        processBtn.innerHTML = 'در حال پردازش... <span class="loading"></span>';
        
        const options = this.optionsBuilder.buildOptions();
        options.file_ids = fileIds;
        
        // Only add exclusion_file_id if it exists
        const exclusionFileId = this.fileIdManager.getExclusionFileId();
        if (exclusionFileId) {
            options.exclusion_file_id = exclusionFileId;
        }
        
        // Clean up options: remove null/undefined, but keep empty arrays/strings/objects
        // Pydantic expects null for Optional fields, not undefined
        const cleanOptions = {};
        for (const [key, value] of Object.entries(options)) {
            // Skip undefined values
            if (value === undefined) continue;
            // Keep all other values including null, empty arrays, empty strings, empty objects
            cleanOptions[key] = value;
        }
        
        // Log request data for debugging
        console.log('Sending process request:', cleanOptions);
        
        try {
            const data = await this.apiClient.post(API_ENDPOINTS.PROCESS, cleanOptions);
            
            if (data.success) {
                showStatus(processStatus, data.message, 'success');
                
                downloadSection.style.display = 'block';
                resultInfo.textContent = `تعداد ردیف‌ها: ${data.rows} | تعداد ستون‌ها: ${data.columns}${data.files_count ? ` | تعداد فایل‌ها: ${data.files_count}` : ''}`;
                downloadLink.href = `${API_ENDPOINTS.DOWNLOAD}/${data.filename}`;
                
                downloadSection.scrollIntoView({ behavior: 'smooth' });
            } else {
                showStatus(processStatus, data.error || 'خطا در پردازش فایل‌ها', 'error');
            }
        } catch (error) {
            // Show detailed error message
            const errorMessage = error.response?.detail || error.response?.error || error.message || 'خطا در ارتباط با سرور';
            showStatus(processStatus, errorMessage, 'error');
            console.error('Process error:', error);
            // Log error details for debugging
            if (error.response) {
                console.error('Error response:', error.response);
            }
        } finally {
            processBtn.disabled = false;
            processBtn.innerHTML = 'پردازش فایل‌ها';
        }
    }
}

