import { defineManifest } from '@crxjs/vite-plugin';

export default defineManifest({
    manifest_version: 3,
    name: 'Clarity Score',
    version: '1.0.0',
    description: 'Enforce clear communication before you hit send',
    permissions: [
        'storage',
        'activeTab'
    ],
    host_permissions: [
        'https://mail.google.com/*',
        'https://*.slack.com/*',
        'https://docs.google.com/*'
    ],
    background: {
        service_worker: 'src/background/background.ts',
        type: 'module'
    },
    content_scripts: [
        {
            matches: [
                'https://mail.google.com/*',
                'https://*.slack.com/*',
                'https://docs.google.com/*'
            ],
            js: [
                'src/content/content.tsx'
            ],
            run_at: 'document_end'
        }
    ],
    action: {
        default_popup: 'popup.html'
    },
    web_accessible_resources: [
        {
            resources: [
                'src/content/injector.tsx'
            ],
            matches: [
                '<all_urls>'
            ]
        }
    ]
});
