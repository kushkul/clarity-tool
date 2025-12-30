export interface AnalyzeRequest {
    text: string;
    context?: 'email' | 'slack' | 'doc' | 'executive';
    user_id?: string;
}

export interface Issue {
    type: string;
    severity: 'high' | 'medium' | 'low';
    message: string;
    location?: {
        start: number;
        end: number;
    };
    suggestion?: string;
}

export interface ScoreBreakdown {
    clarity: number;
    directness: number;
    action_orientation: number;
    structure: number;
}

export interface AnalyzeResponse {
    overall_score: number;
    breakdown: ScoreBreakdown;
    issues: Issue[];
    meets_threshold: boolean;
    required_threshold: number;
    can_send: boolean;
    analysis_time_ms: number;
}

export interface UserSettings {
    enabled: boolean;
    threshold: number;
    show_breakdown: boolean;
    auto_analyze: boolean;
}

export interface Platform {
    name: string;
    detectTextArea: () => HTMLElement | null;
    detectSendButton: () => HTMLElement | null;
    getText: (element: HTMLElement) => string;
    injectWidget: (element: HTMLElement, component: React.ReactElement) => void;
}