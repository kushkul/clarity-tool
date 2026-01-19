import React, { useState, useEffect } from 'react';
import {
    Power,
    Settings as SettingsIcon,
    BarChart3,
    TrendingUp,
    CheckCircle,
    AlertCircle,
    ExternalLink
} from 'lucide-react';

interface UserSettings {
    enabled: boolean;
    threshold: number;
    show_breakdown: boolean;
    auto_analyze: boolean;
}

interface AnalysisStats {
    total_analyses: number;
    average_score: number;
    improvement_trend: number;
    messages_improved: number;
}

export const Popup: React.FC = () => {
    const [enabled, setEnabled] = useState(true);
    const [settings, setSettings] = useState<UserSettings>({
        enabled: true,
        threshold: 70,
        show_breakdown: true,
        auto_analyze: true,
    });
    const [stats, setStats] = useState<AnalysisStats | null>(null);
    const [loading, setLoading] = useState(true);
    const [activeTab, setActiveTab] = useState<'overview' | 'settings'>('overview');

    useEffect(() => {
        loadData();
    }, []);

    const loadData = async () => {
        try {
            // Load settings from storage
            const result = await chrome.storage.sync.get(['settings', 'analysisHistory']);

            if (result.settings) {
                setSettings(result.settings);
                setEnabled(result.settings.enabled);
            }

            // Calculate stats from history
            if (result.analysisHistory && result.analysisHistory.length > 0) {
                const history = result.analysisHistory;
                const avgScore = history.reduce((sum: number, item: any) => sum + item.overall_score, 0) / history.length;

                // Calculate improvement trend (compare first half vs second half)
                const midpoint = Math.floor(history.length / 2);
                const firstHalfAvg = history.slice(0, midpoint).reduce((sum: number, item: any) => sum + item.overall_score, 0) / midpoint;
                const secondHalfAvg = history.slice(midpoint).reduce((sum: number, item: any) => sum + item.overall_score, 0) / (history.length - midpoint);
                const improvement = secondHalfAvg - firstHalfAvg;

                const messagesImproved = history.filter((item: any) => item.overall_score >= settings.threshold).length;

                setStats({
                    total_analyses: history.length,
                    average_score: Math.round(avgScore),
                    improvement_trend: Math.round(improvement),
                    messages_improved: messagesImproved
                });
            }
        } catch (error) {
            console.error('Failed to load data:', error);
        } finally {
            setLoading(false);
        }
    };

    const toggleEnabled = async () => {
        const newEnabled = !enabled;
        setEnabled(newEnabled);

        const newSettings = { ...settings, enabled: newEnabled };
        setSettings(newSettings);

        await chrome.storage.sync.set({ settings: newSettings });

        // Notify content scripts
        const tabs = await chrome.tabs.query({ active: true });
        tabs.forEach(tab => {
            if (tab.id) {
                chrome.tabs.sendMessage(tab.id, {
                    type: 'SETTINGS_UPDATED',
                    settings: newSettings
                }).catch(() => {
                    // Tab might not have content script
                });
            }
        });
    };

    const updateSetting = async (key: keyof UserSettings, value: any) => {
        const newSettings = { ...settings, [key]: value };
        setSettings(newSettings);
        await chrome.storage.sync.set({ settings: newSettings });
    };

    const openDashboard = () => {
        chrome.tabs.create({ url: 'https://dashboard.clarityscore.com' });
    };

    const openSettings = () => {
        chrome.runtime.openOptionsPage();
    };

    if (loading) {
        return (
            <div className="w-80 h-96 flex items-center justify-center bg-white">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
            </div>
        );
    }

    return (
        <div className="w-80 bg-white">
            {/* Header */}
            <div className="p-4 border-b border-gray-200">
                <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                        <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
                            <span className="text-white font-bold text-sm">CS</span>
                        </div>
                        <h1 className="text-lg font-bold text-gray-900">Clarity Score</h1>
                    </div>
                    <button
                        onClick={toggleEnabled}
                        className={`p-2 rounded-lg transition-all ${enabled
                            ? 'bg-green-100 text-green-600 hover:bg-green-200'
                            : 'bg-gray-100 text-gray-400 hover:bg-gray-200'
                            }`}
                        title={enabled ? 'Disable' : 'Enable'}
                    >
                        <Power className="w-5 h-5" />
                    </button>
                </div>
            </div>

            {/* Tab Navigation */}
            <div className="flex border-b border-gray-200">
                <button
                    onClick={() => setActiveTab('overview')}
                    className={`flex-1 py-3 text-sm font-medium transition-colors ${activeTab === 'overview'
                        ? 'text-blue-600 border-b-2 border-blue-600'
                        : 'text-gray-500 hover:text-gray-700'
                        }`}
                >
                    Overview
                </button>
                <button
                    onClick={() => setActiveTab('settings')}
                    className={`flex-1 py-3 text-sm font-medium transition-colors ${activeTab === 'settings'
                        ? 'text-blue-600 border-b-2 border-blue-600'
                        : 'text-gray-500 hover:text-gray-700'
                        }`}
                >
                    Settings
                </button>
            </div>

            {/* Content */}
            <div className="p-4">
                {activeTab === 'overview' ? (
                    <OverviewTab
                        enabled={enabled}
                        stats={stats}
                        threshold={settings.threshold}
                        onToggleEnabled={toggleEnabled}
                        onOpenDashboard={openDashboard}
                    />
                ) : (
                    <SettingsTab
                        settings={settings}
                        onUpdateSetting={updateSetting}
                        onOpenSettings={openSettings}
                    />
                )}
            </div>
        </div>
    );
};

// Overview Tab Component
const OverviewTab: React.FC<{
    enabled: boolean;
    stats: AnalysisStats | null;
    threshold: number;
    onToggleEnabled: () => void;
    onOpenDashboard: () => void;
}> = ({ enabled, stats, threshold, onToggleEnabled, onOpenDashboard }) => {
    if (!enabled) {
        return (
            <div className="text-center py-8">
                <div className="w-16 h-16 mx-auto mb-4 bg-gray-100 rounded-full flex items-center justify-center">
                    <Power className="w-8 h-8 text-gray-400" />
                </div>
                <h2 className="text-lg font-semibold text-gray-900 mb-2">
                    Clarity Score is Disabled
                </h2>
                <p className="text-sm text-gray-600 mb-6">
                    Enable to start analyzing your messages and improving communication clarity.
                </p>
                <button
                    onClick={onToggleEnabled}
                    className="w-full px-4 py-3 bg-blue-600 text-white rounded-lg font-medium hover:bg-blue-700 transition-colors"
                >
                    Enable Now
                </button>
            </div>
        );
    }

    if (!stats || stats.total_analyses === 0) {
        return (
            <div className="text-center py-8">
                <div className="w-16 h-16 mx-auto mb-4 bg-blue-50 rounded-full flex items-center justify-center">
                    <CheckCircle className="w-8 h-8 text-blue-600" />
                </div>
                <h2 className="text-lg font-semibold text-gray-900 mb-2">
                    Ready to Go!
                </h2>
                <p className="text-sm text-gray-600 mb-6">
                    Start writing in Slack, Gmail, or Google Docs. We'll analyze your messages automatically.
                </p>
                <div className="p-3 bg-green-50 border border-green-200 rounded-lg">
                    <div className="flex items-start gap-2">
                        <CheckCircle className="w-5 h-5 text-green-600 mt-0.5" />
                        <div className="text-left">
                            <p className="text-sm font-medium text-green-900">Active & Monitoring</p>
                            <p className="text-xs text-green-700 mt-1">
                                Minimum score required: {threshold}/100
                            </p>
                        </div>
                    </div>
                </div>
            </div>
        );
    }

    return (
        <div className="space-y-4">
            {/* Status Card */}
            <div className="p-3 bg-green-50 border border-green-200 rounded-lg">
                <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                        <CheckCircle className="w-5 h-5 text-green-600" />
                        <span className="text-sm font-medium text-green-900">Active</span>
                    </div>
                    <span className="text-xs text-green-700">
                        Threshold: {threshold}/100
                    </span>
                </div>
            </div>

            {/* Stats Grid */}
            <div className="grid grid-cols-2 gap-3">
                <StatCard
                    icon={<BarChart3 className="w-5 h-5 text-blue-600" />}
                    label="Avg Score"
                    value={stats.average_score}
                    color="blue"
                />
                <StatCard
                    icon={<TrendingUp className="w-5 h-5 text-purple-600" />}
                    label="Improvement"
                    value={`${stats.improvement_trend > 0 ? '+' : ''}${stats.improvement_trend}`}
                    color="purple"
                />
            </div>

            {/* Messages Analyzed */}
            <div className="p-4 bg-gray-50 rounded-lg">
                <div className="flex items-center justify-between mb-2">
                    <span className="text-sm text-gray-700">Messages Analyzed</span>
                    <span className="text-2xl font-bold text-gray-900">{stats.total_analyses}</span>
                </div>
                <div className="flex items-center justify-between text-xs">
                    <span className="text-gray-600">Passed threshold</span>
                    <span className="font-medium text-green-600">
                        {stats.messages_improved} ({Math.round((stats.messages_improved / stats.total_analyses) * 100)}%)
                    </span>
                </div>
            </div>

            {/* Quick Tip */}
            <div className="p-3 bg-blue-50 border border-blue-200 rounded-lg">
                <div className="flex items-start gap-2">
                    <AlertCircle className="w-4 h-4 text-blue-600 mt-0.5 flex-shrink-0" />
                    <div>
                        <p className="text-xs font-medium text-blue-900">Quick Tip</p>
                        <p className="text-xs text-blue-700 mt-1">
                            Avoid hedge words like "maybe" and "perhaps" for stronger communication.
                        </p>
                    </div>
                </div>
            </div>

            {/* Dashboard Button */}
            <button
                onClick={onOpenDashboard}
                className="w-full flex items-center justify-center gap-2 p-3 bg-gray-900 text-white rounded-lg hover:bg-gray-800 transition-colors"
            >
                <ExternalLink className="w-4 h-4" />
                View Full Dashboard
            </button>
        </div>
    );
};

// Settings Tab Component
const SettingsTab: React.FC<{
    settings: UserSettings;
    onUpdateSetting: (key: keyof UserSettings, value: any) => void;
    onOpenSettings: () => void;
}> = ({ settings, onUpdateSetting, onOpenSettings }) => {
    return (
        <div className="space-y-4">
            {/* Threshold Setting */}
            <div>
                <label className="block text-sm font-medium text-gray-900 mb-2">
                    Minimum Score Threshold
                </label>
                <div className="flex items-center gap-3">
                    <input
                        type="range"
                        min="50"
                        max="90"
                        step="5"
                        value={settings.threshold}
                        onChange={(e) => onUpdateSetting('threshold', parseInt(e.target.value))}
                        className="flex-1"
                    />
                    <span className="text-lg font-bold text-gray-900 w-12 text-right">
                        {settings.threshold}
                    </span>
                </div>
                <p className="text-xs text-gray-600 mt-1">
                    Messages below this score will be blocked from sending
                </p>
            </div>

            {/* Toggle Settings */}
            <div className="space-y-3">
                <ToggleSetting
                    label="Auto-analyze while typing"
                    description="Analyze text automatically as you type"
                    checked={settings.auto_analyze}
                    onChange={(checked) => onUpdateSetting('auto_analyze', checked)}
                />

                <ToggleSetting
                    label="Show score breakdown"
                    description="Display detailed breakdown of clarity, directness, etc."
                    checked={settings.show_breakdown}
                    onChange={(checked) => onUpdateSetting('show_breakdown', checked)}
                />
            </div>

            {/* Divider */}
            <div className="border-t border-gray-200 my-4"></div>

            {/* Advanced Settings Button */}
            <button
                onClick={onOpenSettings}
                className="w-full flex items-center justify-center gap-2 p-3 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
            >
                <SettingsIcon className="w-4 h-4" />
                Advanced Settings
            </button>

            {/* Help & Support */}
            <div className="pt-4 border-t border-gray-200">
                <p className="text-xs text-gray-600 mb-2">Need Help?</p>
                <div className="space-y-2">
                    <a
                        href="https://docs.clarityscore.com"
                        target="_blank"
                        rel="noopener noreferrer"
                        className="flex items-center justify-between p-2 hover:bg-gray-50 rounded text-sm text-gray-700"
                    >
                        <span>Documentation</span>
                        <ExternalLink className="w-3 h-3" />
                    </a>

                    <a
                        href="https://support.clarityscore.com"
                        target="_blank"
                        rel="noopener noreferrer"
                        className="flex items-center justify-between p-2 hover:bg-gray-50 rounded text-sm text-gray-700"
                    >
                        <span>Support</span>
                        <ExternalLink className="w-3 h-3" />
                    </a>
                </div>
            </div>
        </div>
    );
};

// Stat Card Component
const StatCard: React.FC<{
    icon: React.ReactNode;
    label: string;
    value: string | number;
    color: string;
}> = ({ icon, label, value, color }) => {
    const colorClasses = {
        blue: 'bg-blue-50 border-blue-200',
        purple: 'bg-purple-50 border-purple-200',
    };

    return (
        <div className={`p-3 border rounded-lg ${colorClasses[color as keyof typeof colorClasses]}`}>
            <div className="flex items-center gap-2 mb-1">
                {icon}
                <span className="text-xs text-gray-600">{label}</span>
            </div>
            <p className="text-2xl font-bold text-gray-900">{value}</p>
        </div>
    );
};

// Toggle Setting Component
const ToggleSetting: React.FC<{
    label: string;
    description: string;
    checked: boolean;
    onChange: (checked: boolean) => void;
}> = ({ label, description, checked, onChange }) => {
    return (
        <div className="flex items-start justify-between">
            <div className="flex-1">
                <p className="text-sm font-medium text-gray-900">{label}</p>
                <p className="text-xs text-gray-600 mt-0.5">{description}</p>
            </div>
            <button
                onClick={() => onChange(!checked)}
                className={`relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none focus:ring-2 focus:ring-blue-600 focus:ring-offset-2 ${checked ? 'bg-blue-600' : 'bg-gray-200'
                    }`}
            >
                <span
                    className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out ${checked ? 'translate-x-5' : 'translate-x-0'
                        }`}
                />
            </button>
        </div>
    );
};