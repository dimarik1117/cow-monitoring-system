import { domElements } from './dom.js';

export function showLoading() {
    const { loading, processBtn } = domElements;
    loading.style.display = 'block';
    processBtn.disabled = true;
    hideMessages();
}

export function hideLoading() {
    const { loading, processBtn } = domElements;
    loading.style.display = 'none';
    processBtn.disabled = false;
}

export function showError(message) {
    const { errorMessage, errorText } = domElements;
    errorText.textContent = message;
    errorMessage.style.display = 'flex';
}

export function showSuccess(message) {
    const { successMessage, successText } = domElements;
    successText.textContent = message;
    successMessage.style.display = 'flex';
}

export function hideMessages() {
    const { errorMessage, successMessage } = domElements;
    errorMessage.style.display = 'none';
    successMessage.style.display = 'none';
}

export function updateUIWithResults(data) {
    const {
        resultImageContainer,
        statsContainer,
        downloadSection,
        pdfDownload,
        cowCount,
        totalObjects,
        avgConfidence,
        processingTime
    } = domElements;
    
    resultImageContainer.innerHTML = `<img class="image-container__img" src="${data.processed_image_url}" alt="Результат детекции">`;
    
    cowCount.textContent = data.cow_count;
    totalObjects.textContent = data.total_objects;
    avgConfidence.textContent = data.average_confidence;
    processingTime.textContent = data.processing_time;
    statsContainer.style.display = 'block';
    
    const timestamp = new Date().toISOString().slice(0, 10);
    pdfDownload.href = data.pdf_report_url;
    pdfDownload.download = `cow_report_${timestamp}.pdf`;
    downloadSection.style.display = 'block';
}

export function updateConfidenceValue(value) {
    const { confidenceValue } = domElements;
    confidenceValue.textContent = value;
}