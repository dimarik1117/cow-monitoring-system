import { updateUIWithResults, showError, showSuccess, showLoading, hideLoading } from './ui.js';
import { loadHistory } from './history.js';

const API = {
    DETECT: '/api/detect',
    HISTORY: '/api/history',
    STATISTICS: '/api/statistics',
    REPORT: '/api/report'
};

export async function processImage(file, confidence) {
    if (!file) return;
    
    showLoading();
    
    const formData = new FormData();
    formData.append('file', file);
    formData.append('confidence', confidence);
    
    try {
        const response = await fetch(API.DETECT, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Ошибка обработки');
        }
        
        updateUIWithResults(data);
        showSuccess(`Успешно обнаружено ${data.cow_count} коров!`);
        
        loadHistory();
        
        return data;
        
    } catch (error) {
        showError(`Ошибка: ${error.message}`);
        throw error;
    } finally {
        hideLoading();
    }
}

export async function fetchHistory() {
    try {
        const response = await fetch(API.HISTORY);
        if (!response.ok) throw new Error('Ошибка загрузки истории');
        return await response.json();
    } catch (error) {
        console.error('Ошибка загрузки истории:', error);
        return [];
    }
}

export async function fetchStatistics() {
    try {
        const response = await fetch(API.STATISTICS);
        if (!response.ok) throw new Error('Ошибка загрузки статистики');
        return await response.json();
    } catch (error) {
        console.error('Ошибка загрузки статистики:', error);
        return {};
    }
}

export async function fetchReport(reportId) {
    try {
        const response = await fetch(`${API.REPORT}/${reportId}`);
        if (!response.ok) throw new Error('Отчет не найден');
        return await response.json();
    } catch (error) {
        console.error('Ошибка загрузки отчета:', error);
        return null;
    }
}