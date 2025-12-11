/**
 * Internationalization (i18n) System
 * Handles language switching and translations
 */
import { translations } from './translations.js';

class I18n {
    constructor() {
        this.storageKey = 'language_preference';
        this.currentLanguage = this.getStoredLanguage() || 'fa'; // Default to Persian
        this.translations = translations;
        this.init();
    }

    /**
     * Initialize i18n system
     */
    init() {
        this.applyLanguage(this.currentLanguage);
        this.updateDocumentDirection();
    }

    /**
     * Get stored language preference from localStorage
     * @returns {string|null} Language code or null
     */
    getStoredLanguage() {
        try {
            return localStorage.getItem(this.storageKey);
        } catch (e) {
            return null;
        }
    }

    /**
     * Apply language to document
     * @param {string} lang - Language code ('fa' or 'en')
     */
    applyLanguage(lang) {
        if (lang !== 'fa' && lang !== 'en') {
            lang = 'fa'; // Default to Persian
        }
        
        this.currentLanguage = lang;
        this.storeLanguage(lang);
        this.updateDocumentDirection();
        this.translatePage();
    }

    /**
     * Update document direction based on language
     */
    updateDocumentDirection() {
        const html = document.documentElement;
        if (this.currentLanguage === 'fa') {
            html.setAttribute('dir', 'rtl');
            html.setAttribute('lang', 'fa');
        } else {
            html.setAttribute('dir', 'ltr');
            html.setAttribute('lang', 'en');
        }
    }

    /**
     * Store language preference in localStorage
     * @param {string} lang - Language code
     */
    storeLanguage(lang) {
        try {
            localStorage.setItem(this.storageKey, lang);
        } catch (e) {
            console.warn('Could not store language preference:', e);
        }
    }

    /**
     * Translate a key
     * @param {string} key - Translation key
     * @param {object} params - Optional parameters for string interpolation
     * @returns {string} Translated text
     */
    t(key, params = {}) {
        const translation = this.translations[this.currentLanguage]?.[key] || 
                          this.translations['fa']?.[key] || 
                          key;
        
        // Simple parameter replacement
        if (Object.keys(params).length > 0) {
            return translation.replace(/\{(\w+)\}/g, (match, paramKey) => {
                return params[paramKey] !== undefined ? params[paramKey] : match;
            });
        }
        
        return translation;
    }

    /**
     * Translate all elements with data-i18n attribute
     */
    translatePage() {
        const elements = document.querySelectorAll('[data-i18n]');
        elements.forEach(element => {
            const key = element.getAttribute('data-i18n');
            const translation = this.t(key);
            
            // Handle different element types
            if (element.tagName === 'INPUT' && element.type === 'text') {
                element.placeholder = translation;
            } else if (element.tagName === 'INPUT' && element.type === 'submit') {
                element.value = translation;
            } else if (element.tagName === 'TITLE') {
                element.textContent = translation;
            } else {
                element.textContent = translation;
            }
        });
    }

    /**
     * Get current language
     * @returns {string} Current language code
     */
    getCurrentLanguage() {
        return this.currentLanguage;
    }

    /**
     * Set language
     * @param {string} lang - Language code ('fa' or 'en')
     */
    setLanguage(lang) {
        this.applyLanguage(lang);
    }

    /**
     * Toggle between Persian and English
     */
    toggleLanguage() {
        const newLang = this.currentLanguage === 'fa' ? 'en' : 'fa';
        this.applyLanguage(newLang);
        return newLang;
    }
}

// Export singleton instance
export const i18n = new I18n();

// Export translation function for convenience
export const t = (key, params) => i18n.t(key, params);
