import React, { useState } from 'react';
import { AnalyzeResponse, Issue } from '../types';
import { AlertCircle, AlertTriangle, Info, ChevronDown, ChevronUp } from 'lucide-react';

interface Props {
    result: AnalyzeResponse;
}

export const FeedbackPanel: React.FC<Props> = ({ result }) => {
    const [expanded, setExpanded] = useState(true);

    const getSeverityIcon = (severity: string) => {
        switch (severity) {
            case 'high': return <AlertCircle className="w-4 h-4 text-red-500" />;
            case 'medium': return <AlertTriangle className="w-4 h-4 text-yellow-500" />;
            case 'low': return <Info className="w-4 h-4 text-blue-500" />;
            default: return null;
        }
    };

    const getSeverityColor = (severity: string) => {
        switch (severity) {
            case 'high': return 'border-l-red-500 bg-red-50';
            case 'medium': return 'border-l-yellow-500 bg-yellow-50';
            case 'low': return 'border-l-blue-500 bg-blue-50';
            default: return 'border-l-gray-500 bg-gray-50';
        }
    };

    if (result.issues.length === 0) {
        return (
            <div className="p-4 bg-green-50 border border-green-200 rounded-lg">
                <p className="text-sm text-green-700 font-medium">
                    ✓ No issues found! Your message is clear and direct.
                </p>
            </div>
        );
    }

    return (
        <div className="border border-gray-200 rounded-lg bg-white">
            <button
                onClick={() => setExpanded(!expanded)}
                className="w-full flex items-center justify-between p-3 hover:bg-gray-50"
            >
                <span className="font-medium text-sm">
                    {result.issues.length} Issue{result.issues.length !== 1 ? 's' : ''} Found
                </span>
                {expanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
            </button>

            {expanded && (
                <div className="border-t border-gray-200">
                    {result.issues.map((issue, idx) => (
                        <div key={idx} className={`p-3 border-l-4 ${getSeverityColor(issue.severity)} ${idx !== 0 ? 'border-t border-gray-200' : ''}`}>
                            <div className="flex items-start gap-2">
                                {getSeverityIcon(issue.severity)}
                                <div className="flex-1">
                                    <p className="text-sm font-medium text-gray-900">{issue.message}</p>
                                    {issue.suggestion && (
                                        <p className="text-xs text-gray-600 mt-1">
                                            <span className="font-medium">Suggestion:</span> {issue.suggestion}
                                        </p>
                                    )}
                                </div>
                            </div>
                        </div>
                    ))}
                </div>
            )}

            {/* Score Breakdown */}
            {expanded && (
                <div className="p-3 border-t border-gray-200 bg-gray-50">
                    <p className="text-xs font-medium text-gray-700 mb-2">Score Breakdown:</p>
                    <div className="grid grid-cols-2 gap-2">
                        <ScoreBar label="Clarity" score={result.breakdown.clarity} />
                        <ScoreBar label="Directness" score={result.breakdown.directness} />
                        <ScoreBar label="Action" score={result.breakdown.action_orientation} />
                        <ScoreBar label="Structure" score={result.breakdown.structure} />
                    </div>
                </div>
            )}
        </div>
    );
};

const ScoreBar: React.FC<{ label: string; score: number }> = ({ label, score }) => {
    const getColor = (s: number) => {
        if (s >= 80) return 'bg-green-500';
        if (s >= 70) return 'bg-yellow-500';
        return 'bg-red-500';
    };

    return (
        <div>
            <div className="flex justify-between text-xs mb-1">
                <span className="text-gray-600">{label}</span>
                <span className="font-medium">{score}</span>
            </div>
            <div className="h-1.5 bg-gray-200 rounded-full overflow-hidden">
                <div
                    className={`h-full ${getColor(score)} transition-all duration-300`}
                    style={{ width: `${score}%` }}
                />
            </div>
        </div>
    );
};