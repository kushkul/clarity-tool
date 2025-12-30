import React from 'react';
import { AnalyzeResponse } from '../types';

interface Props {
    score: AnalyzeResponse | null;
    isLoading: boolean;
}

export const ScoreIndicator: React.FC<Props> = ({ score, isLoading }) => {
    if (isLoading) {
        return (
            <div className="flex items-center gap-2 px-3 py-2 bg-gray-100 rounded-lg">
                <div className="w-4 h-4 border-2 border-blue-500 border-t-transparent rounded-full animate-spin" />
                <span className="text-sm text-gray-600">Analyzing...</span>
            </div>
        );
    }

    if (!score) return null;

    const getScoreColor = (s: number) => {
        if (s >= 80) return 'text-green-600 bg-green-50 border-green-200';
        if (s >= 70) return 'text-yellow-600 bg-yellow-50 border-yellow-200';
        return 'text-red-600 bg-red-50 border-red-200';
    };

    const getScoreLabel = (s: number) => {
        if (s >= 80) return 'Excellent';
        if (s >= 70) return 'Good';
        return 'Needs Work';
    };

    return (
        <div className={`inline-flex items-center gap-2 px-3 py-2 border rounded-lg ${getScoreColor(score.overall_score)}`}>
            <div className="flex items-center gap-1">
                <span className="text-2xl font-bold">{score.overall_score}</span>
                <span className="text-xs">/100</span>
            </div>
            <div className="flex flex-col">
                <span className="text-xs font-semibold">{getScoreLabel(score.overall_score)}</span>
                {!score.can_send && (
                    <span className="text-xs">Score must be ≥{score.required_threshold}</span>
                )}
            </div>
        </div>
    );
};