import React, { useState } from 'react';
import { AlertTriangle } from 'lucide-react';

interface Props {
    onOverride: () => void;
    disabled: boolean;
}

export const OverrideButton: React.FC<Props> = ({ onOverride, disabled }) => {
    const [showConfirm, setShowConfirm] = useState(false);

    if (disabled) return null;

    if (showConfirm) {
        return (
            <div className="flex items-center gap-2 p-2 bg-yellow-50 border border-yellow-300 rounded">
                <AlertTriangle className="w-4 h-4 text-yellow-600" />
                <span className="text-xs text-yellow-800">Send anyway?</span>
                <button
                    onClick={() => {
                        onOverride();
                        setShowConfirm(false);
                    }}
                    className="px-2 py-1 text-xs bg-yellow-600 text-white rounded hover:bg-yellow-700"
                >
                    Yes, Send
                </button>
                <button
                    onClick={() => setShowConfirm(false)}
                    className="px-2 py-1 text-xs bg-gray-200 rounded hover:bg-gray-300"
                >
                    Cancel
                </button>
            </div>
        );
    }

    return (
        <button
            onClick={() => setShowConfirm(true)}
            className="text-xs text-gray-600 hover:text-gray-800 underline"
        >
            Override and send anyway
        </button>
    );
};