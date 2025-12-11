/**
 * Theme Manager
 * Handles theme switching between light and dark modes
 */
class ThemeManager {
    constructor() {
        this.storageKey = 'theme_preference';
        this.currentTheme = this.getStoredTheme() || 'light';
        this.init();
    }

    /**
     * Initialize theme on page load
     */
    init() {
        this.applyTheme(this.currentTheme);
    }

    /**
     * Get stored theme preference from localStorage
     * @returns {string|null} Theme preference or null
     */
    getStoredTheme() {
        try {
            return localStorage.getItem(this.storageKey);
        } catch (e) {
            return null;
        }
    }

    /**
     * Apply theme to document
     * @param {string} theme - Theme name ('light' or 'dark')
     */
    applyTheme(theme) {
        const html = document.documentElement;
        
        if (theme === 'dark') {
            html.setAttribute('data-theme', 'dark');
        } else {
            html.removeAttribute('data-theme');
        }
        
        this.currentTheme = theme;
        this.storeTheme(theme);
    }

    /**
     * Store theme preference in localStorage
     * @param {string} theme - Theme name
     */
    storeTheme(theme) {
        try {
            localStorage.setItem(this.storageKey, theme);
        } catch (e) {
            console.warn('Could not store theme preference:', e);
        }
    }

    /**
     * Toggle between light and dark themes
     */
    toggleTheme() {
        const newTheme = this.currentTheme === 'light' ? 'dark' : 'light';
        this.applyTheme(newTheme);
        return newTheme;
    }

    /**
     * Get current theme
     * @returns {string} Current theme name
     */
    getCurrentTheme() {
        return this.currentTheme;
    }

    /**
     * Set specific theme
     * @param {string} theme - Theme name ('light' or 'dark')
     */
    setTheme(theme) {
        if (theme === 'light' || theme === 'dark') {
            this.applyTheme(theme);
        }
    }
}

// Export singleton instance
export const themeManager = new ThemeManager();
