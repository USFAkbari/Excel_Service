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
        options.exclusion_file_id = this.fileIdManager.getExclusionFileId();
        
        try {
            const data = await this.apiClient.post(API_ENDPOINTS.PROCESS, options);
            
            if (data.success && data.data) {
                showStatus(processStatus, data.data.message, 'success');
                
                downloadSection.style.display = 'block';
                resultInfo.textContent = `تعداد ردیف‌ها: ${data.data.rows} | تعداد ستون‌ها: ${data.data.columns}${data.data.files_count ? ` | تعداد فایل‌ها: ${data.data.files_count}` : ''}`;
                downloadLink.href = `${API_ENDPOINTS.DOWNLOAD}/${data.data.filename}`;
                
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
}

