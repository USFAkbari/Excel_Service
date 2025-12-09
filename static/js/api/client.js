/**
 * Base API client
 */
import { API_ENDPOINTS } from './endpoints.js';

export class ApiClient {
    /**
     * Make a POST request
     */
    async post(endpoint, data = null, isFormData = false) {
        const options = {
            method: 'POST',
        };
        
        if (isFormData) {
            options.body = data;
        } else {
            options.headers = { 'Content-Type': 'application/json' };
            options.body = JSON.stringify(data);
        }
        
        const response = await fetch(endpoint, options);
        return await response.json();
    }
    
    /**
     * Make a GET request
     */
    async get(endpoint) {
        const response = await fetch(endpoint);
        return await response.json();
    }
}

// Export singleton instance
export const apiClient = new ApiClient();

