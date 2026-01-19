import { AnalyzeRequest, AnalyzeResponse } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'https://api.clarityscore.com/api/v1';

class ApiClient {
    private token: string | null = null;

    async setToken(token: string) {
        this.token = token;
        await chrome.storage.local.set({ auth_token: token });
    }

    async getToken(): Promise<string | null> {
        if (this.token) return this.token;

        const result = await chrome.storage.local.get('auth_token');
        this.token = result.auth_token || null;
        return this.token;
    }

    async analyze(request: AnalyzeRequest): Promise<AnalyzeResponse> {
        const token = await this.getToken();

        const response = await fetch(`${API_BASE_URL}/analyze`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                ...(token && { 'Authorization': `Bearer ${token}` })
            },
            body: JSON.stringify(request)
        });

        if (!response.ok) {
            const error = await response.json().catch(() => ({}));
            throw new Error(error.detail || 'Analysis failed');
        }

        return response.json();
    }

    async analyzeBatch(texts: string[]): Promise<any> {
        const token = await this.getToken();

        const response = await fetch(`${API_BASE_URL}/analyze/batch`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                ...(token && { 'Authorization': `Bearer ${token}` })
            },
            body: JSON.stringify(texts)
        });

        if (!response.ok) {
            throw new Error('Batch analysis failed');
        }

        return response.json();
    }
}

export const apiClient = new ApiClient();