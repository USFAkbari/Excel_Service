/**
 * Statistics feature module
 */
import { apiClient } from '../../api/client.js';
import { API_ENDPOINTS } from '../../api/endpoints.js';
import { fileIdManager } from '../../utils/file-id-manager.js';

export class StatisticsFeature {
    constructor(apiClient, fileIdManager) {
        this.apiClient = apiClient;
        this.fileIdManager = fileIdManager;
    }
    
    async showStatistics(container, section) {
        try {
            const fileIds = this.fileIdManager.getFileIds();
            if (!fileIds || fileIds.length === 0) {
                return;
            }
            
            const data = await this.apiClient.post(API_ENDPOINTS.STATISTICS, {
                file_ids: fileIds,
                columns: null
            });
            
            if (data.success && data.data) {
                this.renderStatistics(container, data.data.statistics);
                section.style.display = 'block';
                section.scrollIntoView({ behavior: 'smooth' });
            }
        } catch (error) {
            console.error('Statistics error:', error);
        }
    }
    
    renderStatistics(container, statistics) {
        container.innerHTML = '';
        
        Object.keys(statistics).forEach(col => {
            const stats = statistics[col];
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
    }
}

