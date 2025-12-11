/**
 * Base API client
 */
import { API_ENDPOINTS } from './endpoints.js';
import { apiConfig } from '../utils/api-config.js';

export class ApiClient {
    /**
     * Build full URL from endpoint
     * @param {string} endpoint - API endpoint path
     * @returns {string} Full URL
     */
    buildUrl(endpoint) {
        const baseUrl = apiConfig.getBaseUrl();
        // Remove trailing slash from baseUrl and leading slash from endpoint
        const cleanBase = baseUrl.replace(/\/$/, '');
        const cleanEndpoint = endpoint.startsWith('/') ? endpoint : `/${endpoint}`;
        return `${cleanBase}${cleanEndpoint}`;
    }

    /**
     * Make a POST request
     */
    async post(endpoint, data = null, isFormData = false) {
        const url = this.buildUrl(endpoint);
        const options = {
            method: 'POST',
        };
        
        if (isFormData) {
            options.body = data;
        } else {
            options.headers = { 'Content-Type': 'application/json' };
            options.body = JSON.stringify(data);
        }
        
        const response = await fetch(url, options);
        
        // Check if response is ok
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ 
                error: `HTTP ${response.status}: ${response.statusText}` 
            }));
            // Throw error with response data
            const error = new Error(errorData.detail || errorData.error || 'Request failed');
            error.response = errorData;
            error.status = response.status;
            throw error;
        }
        
        return await response.json();
    }
    
    /**
     * Make a GET request
     */
    async get(endpoint) {
        const url = this.buildUrl(endpoint);
        const response = await fetch(url);
        return await response.json();
    }
}

// Export singleton instance
export const apiClient = new ApiClient();

