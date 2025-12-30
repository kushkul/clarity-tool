import { create } from 'zustand';
import { AnalyzeResponse, UserSettings } from '../types';

interface StoreState {
    // Current analysis
    currentScore: AnalyzeResponse | null;
    isAnalyzing: boolean;

    // Settings
    settings: UserSettings;

    // History
    analysisHistory: AnalyzeResponse[];

    // Actions
    setCurrentScore: (score: AnalyzeResponse | null) => void;
    setAnalyzing: (analyzing: boolean) => void;
    updateSettings: (settings: Partial<UserSettings>) => void;
    addToHistory: (score: AnalyzeResponse) => void;
    clearHistory: () => void;
}

export const useStore = create<StoreState>((set) => ({
    currentScore: null,
    isAnalyzing: false,
    settings: {
        enabled: true,
        threshold: 70,
        show_breakdown: true,
        auto_analyze: true,
    },
    analysisHistory: [],

    setCurrentScore: (score) => set({ currentScore: score }),

    setAnalyzing: (analyzing) => set({ isAnalyzing: analyzing }),

    updateSettings: (newSettings) =>
        set((state) => ({
            settings: { ...state.settings, ...newSettings }
        })),

    addToHistory: (score) =>
        set((state) => ({
            analysisHistory: [score, ...state.analysisHistory].slice(0, 50) // Keep last 50
        })),

    clearHistory: () => set({ analysisHistory: [] }),
}));