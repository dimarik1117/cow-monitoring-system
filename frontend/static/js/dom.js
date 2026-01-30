export const domElements = {
    fileInput: document.getElementById('fileInput'),
    uploadArea: document.getElementById('uploadArea'),
    selectedFile: document.getElementById('selectedFile'),
    fileName: document.getElementById('fileName'),
    processBtn: document.getElementById('processBtn'),
    confidenceSlider: document.getElementById('confidence'),
    confidenceValue: document.getElementById('confidenceValue'),
    loading: document.getElementById('loading'),
    
    errorMessage: document.getElementById('errorMessage'),
    errorText: document.getElementById('errorText'),
    successMessage: document.getElementById('successMessage'),
    successText: document.getElementById('successText'),
    
    resultImageContainer: document.getElementById('resultImageContainer'),
    statsContainer: document.getElementById('statsContainer'),
    downloadSection: document.getElementById('downloadSection'),
    historyList: document.getElementById('historyList'),
    pdfDownload: document.getElementById('pdfDownload'),
    
    cowCount: document.getElementById('cowCount'),
    totalObjects: document.getElementById('totalObjects'),
    avgConfidence: document.getElementById('avgConfidence'),
    processingTime: document.getElementById('processingTime')
};

export function validateDOMElements() {
    const missingElements = [];
    
    for (const [key, element] of Object.entries(domElements)) {
        if (!element) {
            missingElements.push(key);
        }
    }
    
    if (missingElements.length > 0) {
        console.error('Missing DOM elements:', missingElements);
        return false;
    }
    
    return true;
}