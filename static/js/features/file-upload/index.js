/**
 * File upload feature module
 */
import { FileUploadHandler } from './upload-handler.js';
import { FileListManager } from './file-list.js';

export class FileUploadFeature {
    constructor(apiClient, fileIdManager) {
        this.handler = new FileUploadHandler(apiClient, fileIdManager);
        this.fileList = new FileListManager();
    }
    
    initialize(uploadArea, fileInput, fileList, uploadStatus) {
        // Setup drag and drop
        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('file-upload__area--dragover');
        });
        
        uploadArea.addEventListener('dragleave', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('file-upload__area--dragover');
        });
        
        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('file-upload__area--dragover');
            
            const files = Array.from(e.dataTransfer.files).filter(file => 
                file.name.endsWith('.xlsx') || file.name.endsWith('.xls')
            );
            
            if (files.length > 0) {
                this.handleFiles(files, fileList, uploadStatus);
            }
        });
        
        // Setup click to upload
        uploadArea.addEventListener('click', () => fileInput.click());
        
        // Setup file input change
        fileInput.addEventListener('change', (e) => {
            const files = Array.from(e.target.files);
            if (files.length > 0) {
                this.handleFiles(files, fileList, uploadStatus);
            }
        });
    }
    
    async handleFiles(files, fileList, uploadStatus) {
        this.fileList.displayFileList(fileList, files);
        const result = await this.handler.uploadFiles(files, uploadStatus);
        return result;
    }
}

