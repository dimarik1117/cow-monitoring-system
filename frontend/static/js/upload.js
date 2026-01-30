import { domElements } from './dom.js';

export function initializeUploadHandlers() {
    const { uploadArea, fileInput } = domElements;
    
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = '#00f2fe';
        uploadArea.style.transform = 'translateY(-5px)';
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.style.borderColor = '#4facfe';
        uploadArea.style.transform = 'translateY(0)';
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = '#4facfe';
        uploadArea.style.transform = 'translateY(0)';
        
        if (e.dataTransfer.files.length) {
            fileInput.files = e.dataTransfer.files;
            handleFileSelect();
        }
    });

    uploadArea.addEventListener('click', () => {
        fileInput.click();
    });

    fileInput.addEventListener('change', handleFileSelect);
}

function handleFileSelect() {
    const { fileInput, selectedFile, fileName, processBtn, resultImageContainer, statsContainer, downloadSection } = domElements;
    
    if (fileInput.files.length > 0) {
        const file = fileInput.files[0];
        fileName.textContent = file.name;
        selectedFile.style.display = 'flex';
        processBtn.disabled = false;
        
        const reader = new FileReader();
        reader.onload = function(e) {
            resultImageContainer.innerHTML = `<img class="image-container__img" src="${e.target.result}" alt="Загруженное изображение">`;
            statsContainer.style.display = 'none';
            downloadSection.style.display = 'none';
        }
        reader.readAsDataURL(file);
    }
}

export function getSelectedFile() {
    const { fileInput } = domElements;
    return fileInput.files[0];
}

export function getConfidenceValue() {
    const { confidenceSlider } = domElements;
    return confidenceSlider.value;
}