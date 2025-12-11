/**
 * API Configuration System
 * Handles host-based API URL detection and configuration
 */
class ApiConfig {
    constructor() {
        this.defaultHost = 'shamim313.com';
        this.defaultApiUrl = 'https://shamim313.com';
        this.storageKey = 'api_base_url';
    }

    /**
     * Get the base API URL based on host or configuration
     * @returns {string} Base API URL
     */
    getBaseUrl() {
        // Check localStorage for user override
        const storedUrl = localStorage.getItem(this.storageKey);
        if (storedUrl) {
            return storedUrl;
        }

        // Check environment variable (for build-time configuration)
        // In browser, this would be set via window.API_BASE_URL
        if (typeof window !== 'undefined' && window.API_BASE_URL) {
            return window.API_BASE_URL;
        }

        // Auto-detect based on hostname
        const hostname = window.location.hostname;
        
        if (hostname === this.defaultHost || hostname.includes(this.defaultHost)) {
            return this.defaultApiUrl;
        }

        // For localhost or other hosts, use relative paths (same origin)
        if (hostname === 'localhost' || hostname === '127.0.0.1' || hostname === '') {
            return '';
        }

        // For other hosts, use current origin
        return window.location.origin;
    }

    /**
     * Set custom API base URL
     * @param {string} url - Base URL to set
     */
    setBaseUrl(url) {
        if (url && url.trim()) {
            localStorage.setItem(this.storageKey, url.trim());
        } else {
            localStorage.removeItem(this.storageKey);
        }
    }

    /**
     * Get current API base URL (without setting)
     * @returns {string} Current base URL
     */
    getCurrentBaseUrl() {
        return this.getBaseUrl();
    }

    /**
     * Reset to default configuration
     */
    reset() {
        localStorage.removeItem(this.storageKey);
    }
}

// Export singleton instance
export const apiConfig = new ApiConfig();
