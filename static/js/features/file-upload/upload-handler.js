/**
 * File upload handler
 */
import { apiClient } from '../../api/client.js';
import { API_ENDPOINTS } from '../../api/endpoints.js';
import { fileIdManager } from '../../utils/file-id-manager.js';
import { showStatus } from '../../utils/error-handler.js';
import { t } from '../../utils/i18n.js';

export class FileUploadHandler {
    constructor(apiClient, fileIdManager) {
        this.apiClient = apiClient;
        this.fileIdManager = fileIdManager;
    }
    
    async uploadFiles(files, statusElement) {
        if (files.length === 0) {
            showStatus(statusElement, t('uploadError'), 'error');
            return null;
        }
        
        showStatus(statusElement, t('uploading'), 'info');
        
        const formData = new FormData();
        files.forEach(file => {
            formData.append('files', file);
        });
        
        try {
            const data = await this.apiClient.post(API_ENDPOINTS.UPLOAD, formData, true);
            
            if (data.success) {
                this.fileIdManager.setFileIds(data.file_ids);
                showStatus(statusElement, data.message || t('uploadSuccess'), 'success');
                
                // Populate column lists if available
                if (data.columns && window.populateColumnLists) {
                    window.populateColumnLists(data.columns);
                }
                
                // Enable buttons after successful upload
                const previewBtn = document.getElementById('previewBtn');
                const statisticsBtn = document.getElementById('statisticsBtn');
                const processBtn = document.getElementById('processBtn');
                
                if (previewBtn) previewBtn.disabled = false;
                if (statisticsBtn) statisticsBtn.disabled = false;
                if (processBtn) processBtn.disabled = false;
                
                return data;
            } else {
                showStatus(statusElement, data.error || t('uploadError'), 'error');
                return null;
            }
        } catch (error) {
            showStatus(statusElement, t('uploadError'), 'error');
            console.error('Upload error:', error);
            return null;
        }
    }
    
    async uploadExclusionFile(file, statusElement, infoElement) {
        if (!file) return null;
        
        const formData = new FormData();
        formData.append('file', file);
        
        showStatus(statusElement, t('uploading'), 'info');
        
        try {
            const data = await this.apiClient.post(API_ENDPOINTS.UPLOAD_EXCLUSION, formData, true);
            
            if (data.success) {
                this.fileIdManager.setExclusionFileId(data.file_id);
                showStatus(statusElement, data.message || t('uploadSuccess'), 'success');
                return data;
            } else {
                showStatus(statusElement, data.error || t('uploadError'), 'error');
                return null;
            }
        } catch (error) {
            showStatus(statusElement, t('uploadError'), 'error');
            console.error('Exclusion upload error:', error);
            return null;
        }
    }
}

