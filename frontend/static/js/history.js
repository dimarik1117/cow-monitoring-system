import { fetchHistory } from './api.js';
import { domElements } from './dom.js';

export async function loadHistory() {
    try {
        const history = await fetchHistory();
        displayHistory(history);
    } catch (error) {
        console.error('Ошибка загрузки истории:', error);
    }
}

export function displayHistory(history) {
    const { historyList } = domElements;
    
    if (!historyList) return;
    
    historyList.innerHTML = '';
    
    const recentHistory = history.slice(-10).reverse();
    
    recentHistory.forEach(item => {
        const date = new Date(item.timestamp).toLocaleString();
        const historyItem = document.createElement('div');
        historyItem.className = 'history__item';
        historyItem.innerHTML = `
            <strong>${item.filename}</strong>
            <small>${date}</small>
            <div style="margin-top: 5px; display: flex; justify-content: space-between;">
                <span>Коров: ${item.cow_count}</span>
                <span>Время: ${item.processing_time}с</span>
            </div>
        `;
        historyList.appendChild(historyItem);
    });
}

export function formatDateForHistory(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString('ru-RU', {
        day: '2-digit',
        month: '2-digit',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}