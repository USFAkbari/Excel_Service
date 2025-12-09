/**
 * File ID manager for stateless file handling
 */
export class FileIdManager {
    constructor() {
        this.fileIds = [];
        this.exclusionFileId = null;
    }
    
    /**
     * Set uploaded file IDs
     */
    setFileIds(fileIds) {
        this.fileIds = fileIds || [];
    }
    
    /**
     * Get file IDs
     */
    getFileIds() {
        return this.fileIds;
    }
    
    /**
     * Set exclusion file ID
     */
    setExclusionFileId(fileId) {
        this.exclusionFileId = fileId;
    }
    
    /**
     * Get exclusion file ID
     */
    getExclusionFileId() {
        return this.exclusionFileId;
    }
    
    /**
     * Clear all file IDs
     */
    clear() {
        this.fileIds = [];
        this.exclusionFileId = null;
    }
}

// Export singleton instance
export const fileIdManager = new FileIdManager();

