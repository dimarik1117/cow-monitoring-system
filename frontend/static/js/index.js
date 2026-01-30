import { domElements, validateDOMElements } from './dom.js';
import { initializeUploadHandlers, getSelectedFile, getConfidenceValue } from './upload.js';
import { processImage } from './api.js';
import { updateConfidenceValue } from './ui.js';
import { loadHistory } from './history.js';

function initializeApp() {
    console.log('Инициализация Cow Monitoring System...');
    
    if (!validateDOMElements()) {
        console.error('Не удалось найти все необходимые DOM элементы');
        return;
    }
    
    initializeUploadHandlers();
    
    const { confidenceSlider } = domElements;
    confidenceSlider.addEventListener('input', () => {
        updateConfidenceValue(confidenceSlider.value);
    });
    
    const { processBtn } = domElements;
    processBtn.addEventListener('click', handleProcessClick);
    
    loadHistory();
    
    console.log('Приложение успешно инициализировано');
}

async function handleProcessClick() {
    try {
        const file = getSelectedFile();
        const confidence = getConfidenceValue();
        
        if (!file) {
            alert('Пожалуйста, выберите файл для обработки');
            return;
        }
        
        await processImage(file, confidence);
        
    } catch (error) {
        console.error('Ошибка обработки:', error);
    }
}

window.handleProcessClick = handleProcessClick;
window.loadHistory = loadHistory;

if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initializeApp);
} else {
    initializeApp();
}

export {
    initializeApp,
    handleProcessClick
};