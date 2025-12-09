/**
 * File list manager
 */
import { formatFileSize } from '../../utils/error-handler.js';

export class FileListManager {
    displayFileList(container, files) {
        if (!container) return;
        
        container.innerHTML = '';
        files.forEach((file) => {
            const fileItem = document.createElement('div');
            fileItem.className = 'file-upload__file-item';
            fileItem.innerHTML = `
                <span class="file-upload__file-name">${file.name}</span>
                <span class="file-upload__file-size">${formatFileSize(file.size)}</span>
            `;
            container.appendChild(fileItem);
        });
    }
}

