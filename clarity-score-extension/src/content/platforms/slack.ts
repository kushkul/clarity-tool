import { Platform } from '../../types';

export const slackPlatform: Platform = {
    name: 'Slack',

    detectTextArea: (): HTMLElement | null => {
        // Slack's message input
        const selectors = [
            '[data-qa="message_input"]',
            '.ql-editor[contenteditable="true"]',
            '[role="textbox"][data-qa="slack_kit_message_input"]'
        ];

        for (const selector of selectors) {
            const element = document.querySelector(selector) as HTMLElement;
            if (element) return element;
        }

        return null;
    },

    detectSendButton: (): HTMLElement | null => {
        return document.querySelector('[data-qa="texty_send_button"]') as HTMLElement;
    },

    getText: (element: HTMLElement): string => {
        // Slack uses contenteditable divs
        return element.innerText || element.textContent || '';
    },

    injectWidget: (element: HTMLElement, _component: React.ReactElement): void => {
        const container = document.createElement('div');
        container.id = 'clarity-score-widget';
        container.style.cssText = 'margin-top: 8px; padding: 8px;';

        // Find the message input container
        const parent = element.closest('.c-texty_input') || element.parentElement;
        if (parent) {
            parent.appendChild(container);
        }
    }
};