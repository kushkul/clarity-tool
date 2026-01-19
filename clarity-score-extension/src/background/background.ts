import { apiClient } from './api';
import { AnalyzeRequest } from '../types';

// Cache for results (in-memory, resets on extension reload)
const resultCache = new Map<string, any>();

// Listen for messages from content scripts
chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
    if (message.type === 'ANALYZE_TEXT') {
        handleAnalyze(message.data)
            .then(sendResponse)
            .catch(error => sendResponse({ error: error.message }));
        return true; // Keep channel open for async response
    }

    if (message.type === 'GET_SETTINGS') {
        chrome.storage.sync.get('settings', (result) => {
            sendResponse(result.settings || {});
        });
        return true;
    }

    if (message.type === 'UPDATE_SETTINGS') {
        chrome.storage.sync.set({ settings: message.data }, () => {
            sendResponse({ success: true });
        });
        return true;
    }

    return false; // Explicitly return false for unhandled messages
});

async function handleAnalyze(request: AnalyzeRequest) {
    try {
        // Check cache first
        const cacheKey = `${request.text}-${request.context}`;
        if (resultCache.has(cacheKey)) {
            return { ...resultCache.get(cacheKey), cached: true };
        }

        // Call API
        const result = await apiClient.analyze(request);

        // Cache result (30 min)
        resultCache.set(cacheKey, result);
        setTimeout(() => resultCache.delete(cacheKey), 30 * 60 * 1000);

        return result;
    } catch (error) {
        console.error('Analysis error:', error);
        throw error;
    }
}

// Clear cache periodically
setInterval(() => {
    resultCache.clear();
}, 60 * 60 * 1000); // Every hour