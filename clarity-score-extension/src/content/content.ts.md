import React from 'react';
import ReactDOM from 'react-dom/client';
import { ScoreIndicator } from '../components/ScoreIndicator';
import { FeedbackPanel } from '../components/FeedbackPanel';
import { OverrideButton } from '../components/OverrideButton';
import { slackPlatform } from './platforms/slack';
import { gmailPlatform } from './platforms/gmail';
import { Platform } from '../types';
import { debounce } from '../utils/debounce';

let currentPlatform: Platform | null = null;
let widgetRoot: ReactDOM.Root | null = null;
let originalSendHandler: (() => void) | null = null;

// Detect platform
function detectPlatform(): Platform | null {
    const hostname = window.location.hostname;

    if (hostname.includes('slack.com')) {
        return slackPlatform;
    }
    if (hostname.includes('mail.google.com')) {
        return gmailPlatform;
    }

    return null;
}

// Initialize
function initialize() {
    currentPlatform = detectPlatform();

    if (!currentPlatform) {
        console.log('Clarity Score: Platform not supported');
        return;
    }

    console.log(`Clarity Score: Initialized for ${currentPlatform.name}`);

    // Wait for DOM to be ready
    const checkInterval = setInterval(() => {
        const textArea = currentPlatform!.detectTextArea();
        if (textArea) {
            clearInterval(checkInterval);
            setupTextAreaMonitoring(textArea);
            interceptSendButton();
        }
    }, 1000);
}

// Monitor text area for changes
function setupTextAreaMonitoring(textArea: HTMLElement) {
    let currentText = '';
    let currentScore: any = null;
    let isAnalyzing = false;

    const analyzeText = debounce(async (text: string) => {
        if (!text.trim() || text.length < 10) {
            renderWidget(null, false);
            return;
        }

        isAnalyzing = true;
        renderWidget(currentScore, true);

        try {
            const response = await chrome.runtime.sendMessage({
                type: 'ANALYZE_TEXT',
                data: {
                    text,
                    context: currentPlatform!.name.toLowerCase()
                }
            });

            if (response.error) {
                console.error('Analysis error:', response.error);
                return;
            }

            currentScore = response;
            renderWidget(currentScore, false);
        } catch (error) {
            console.error('Failed to analyze:', error);
        } finally {
            isAnalyzing = false;
        }
    }, 800);

    // Monitor text changes
    const observer = new MutationObserver(() => {
        const newText = currentPlatform!.getText(textArea);
        if (newText !== currentText) {
            currentText = newText;
            analyzeText(newText);
        }
    });

    observer.observe(textArea, {
        childList: true,
        subtree: true,
        characterData: true
    });

    // Also listen for input events
    textArea.addEventListener('input', () => {
        const newText = currentPlatform!.getText(textArea);
        if (newText !== currentText) {
            currentText = newText;
            analyzeText(newText);
        }
    });

    function renderWidget(score: any, loading: boolean) {
        let container = document.getElementById('clarity-score-widget');

        if (!container) {
            container = document.createElement('div');
            container.id = 'clarity-score-widget';
            // Create a proper DOM element for the widget container
            const widgetContainer = document.createElement('div');
            widgetContainer.id = 'clarity-score-widget';
            currentPlatform!.injectWidget(textArea, widgetContainer);
            container = document.getElementById('clarity-score-widget');
        }

        if (!container) return;

        if (!widgetRoot) {
            widgetRoot = ReactDOM.createRoot(container);
        }

        widgetRoot.render(
            <div className="clarity-score-container" >
        <ScoreIndicator score={ score } isLoading = { loading } />
        { score && !loading && (
            <div className="mt-2" >
        <FeedbackPanel result={ score } />
        {!score.can_send && (
            <div className="mt-2" >
        <OverrideButton 
                                    onOverride={() => allowSend()}
    disabled = { false}
        />
        </div>
                        )
}
</div>
                )}
</div>
        );
    }
}

// Intercept send button
function interceptSendButton() {
    const sendButton = currentPlatform!.detectSendButton();

    if (!sendButton) {
        console.log('Clarity Score: Send button not found');
        return;
    }

    // Block send if score is too low
    sendButton.addEventListener('click', (e) => {
        const score = getCurrentScore();

        if (score && !score.can_send && !isOverrideAllowed()) {
            e.preventDefault();
            e.stopPropagation();
            e.stopImmediatePropagation();

            alert(`Your message score is ${score.overall_score}/100. Minimum required: ${score.required_threshold}. Please improve your message or use the override button.`);

            return false;
        }
    }, true); // Capture phase to intercept early
}

let overrideAllowed = false;

function allowSend() {
    overrideAllowed = true;
    setTimeout(() => {
        overrideAllowed = false;
    }, 5000); // 5 second window
}

function isOverrideAllowed() {
    return overrideAllowed;
}

function getCurrentScore() {
    // This is a simplified version - in production, maintain state better
    const widgetElement = document.getElementById('clarity-score-widget');
    if (!widgetElement) return null;

    // Extract score from rendered component (better: use shared state)
    const scoreText = widgetElement.textContent;
    const match = scoreText?.match(/(\d+)\/100/);

    if (match) {
        const score = parseInt(match[1]);
        return {
            overall_score: score,
            can_send: score >= 70,
            required_threshold: 70
        };
    }

    return null;
}

// Start
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initialize);
} else {
    initialize();
}