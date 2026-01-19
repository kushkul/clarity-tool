import React from 'react';

interface Props {
    message?: string;
}

export const LoadingState: React.FC<Props> = ({ message = 'Loading...' }) => {
    return (
        <div className="flex items-center justify-center p-8">
            <div className="text-center">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto mb-2"></div>
                <p className="text-sm text-gray-600">{message}</p>
            </div>
        </div>
    );
};
