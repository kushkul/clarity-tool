import { Platform } from '../../types';

export const gmailPlatform: Platform = {
    name: 'Gmail',

    detectTextArea: (): HTMLElement | null => {
        // Gmail compose window
        const selectors = [
            '[aria-label="Message Body"]',
            'div[role="textbox"][aria-label*="Message"]',
            '.editable[role="textbox"]'
        ];

        for (const selector of selectors) {
            const element = document.querySelector(selector) as HTMLElement;
            if (element && element.isContentEditable) return element;
        }

        return null;
    },

    detectSendButton: (): HTMLElement | null => {
        return document.querySelector('[aria-label*="Send"]') as HTMLElement;
    },

    getText: (element: HTMLElement): string => {
        return element.innerText || element.textContent || '';
    },

    injectWidget: (element: HTMLElement, _component: React.ReactElement): void => {
        const container = document.createElement('div');
        container.id = 'clarity-score-widget';
        container.style.cssText = 'margin: 12px 0; padding: 12px; background: #f9fafb; border-radius: 8px;';

        // Find compose window footer
        const composeWindow = element.closest('.AD') || element.closest('[role="dialog"]');
        if (composeWindow) {
            const footer = composeWindow.querySelector('.btC') || composeWindow.querySelector('[role="toolbar"]');
            if (footer && footer.parentElement) {
                footer.parentElement.insertBefore(container, footer);
            }
        }
    }
};