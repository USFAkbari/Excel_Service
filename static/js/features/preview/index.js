/**
 * Preview feature module
 */
import { apiClient } from '../../api/client.js';
import { API_ENDPOINTS } from '../../api/endpoints.js';
import { fileIdManager } from '../../utils/file-id-manager.js';

export class PreviewFeature {
    constructor(apiClient, fileIdManager) {
        this.apiClient = apiClient;
        this.fileIdManager = fileIdManager;
    }
    
    async showPreview(container, section) {
        try {
            const fileIds = this.fileIdManager.getFileIds();
            if (!fileIds || fileIds.length === 0) {
                return;
            }
            
            const data = await this.apiClient.post(API_ENDPOINTS.PREVIEW, {
                file_ids: fileIds,
                rows: 10
            });
            
            if (data.success && data.data) {
                this.renderPreview(container, data.data);
                section.style.display = 'block';
                section.scrollIntoView({ behavior: 'smooth' });
            }
        } catch (error) {
            console.error('Preview error:', error);
        }
    }
    
    renderPreview(container, previewData) {
        container.innerHTML = '';
        
        const table = document.createElement('table');
        table.style.cssText = 'width: 100%; border-collapse: collapse; margin-top: 10px;';
        
        // Header
        const thead = document.createElement('thead');
        const headerRow = document.createElement('tr');
        previewData.columns.forEach(col => {
            const th = document.createElement('th');
            th.textContent = col;
            th.style.cssText = 'padding: 10px; border: 1px solid #ddd; background: #f5f5f5; text-align: right;';
            headerRow.appendChild(th);
        });
        thead.appendChild(headerRow);
        table.appendChild(thead);
        
        // Body
        const tbody = document.createElement('tbody');
        previewData.preview.forEach(row => {
            const tr = document.createElement('tr');
            previewData.columns.forEach(col => {
                const td = document.createElement('td');
                td.textContent = row[col] || '';
                td.style.cssText = 'padding: 8px; border: 1px solid #ddd; text-align: right;';
                tr.appendChild(td);
            });
            tbody.appendChild(tr);
        });
        table.appendChild(tbody);
        
        container.appendChild(table);
        container.innerHTML += `<p style="margin-top: 10px; color: #666;">نمایش ${previewData.preview_rows} از ${previewData.total_rows} ردیف</p>`;
    }
}

