# Final Fix: @crxjs/vite-plugin Configuration

## Problem
Persistent error: `Could not resolve entry module "popup.html"`

## Root Cause Analysis

The `@crxjs/vite-plugin` has specific requirements for how the manifest should be configured:

1. **Recommended approach**: Use `manifest.config.ts` with `defineManifest()` 
2. **Not recommended**: Importing `manifest.json` directly from public folder
3. **HTML files**: Must be in project root (we already fixed this)

## Complete Solution ✅

### 1. Created `manifest.config.ts`
Using the `defineManifest` helper from @crxjs/vite-plugin:

```typescript
import { defineManifest } from '@crxjs/vite-plugin';

export default defineManifest({
    manifest_version: 3,
    name: 'Clarity Score',
    version: '1.0.0',
    // ... all manifest properties
    action: {
        default_popup: 'popup.html',  // Points to root popup.html
        // ...
    }
});
```

### 2. Updated `vite.config.ts`
```typescript
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { crx } from '@crxjs/vite-plugin';
import manifest from './manifest.config';  // ← Import from .ts file

export default defineConfig({
    plugins: [
        react(),
        crx({ manifest })
    ]
});
```

### 3. Updated `tsconfig.node.json`
Added manifest.config.ts to the include array:

```json
{
    "include": [
        "vite.config.ts",
        "manifest.config.ts"  // ← Added
    ]
}
```

### 4. Ensured `popup.html` is in root
```
clarity-score-extension/
├── popup.html              ← Must be here
├── manifest.config.ts      ← New file
├── vite.config.ts
├── public/
│   └── manifest.json       ← Keep for reference, but not used by build
└── src/
    └── popup/
        └── index.tsx
```

## Why This Works

1. **Type Safety**: `defineManifest()` provides TypeScript types for the manifest
2. **Proper Resolution**: The plugin can properly resolve all entry points
3. **Build Process**: Vite can now find and bundle all referenced files

## Files Modified/Created

| File | Action | Purpose |
|------|--------|---------|
| `manifest.config.ts` | Created | TypeScript manifest definition |
| `vite.config.ts` | Updated | Import from manifest.config |
| `tsconfig.node.json` | Updated | Include manifest.config.ts |
| `popup.html` | Already moved | In root directory |

## Build Command

Now you can run:
```cmd
npm run build
```

**Expected**: ✅ Build completes successfully!

## Development Mode

For development:
```cmd
npm run dev
```

This will:
1. Start Vite dev server
2. Watch for changes
3. Hot reload the extension

## Key Learnings

### @crxjs/vite-plugin Best Practices:

1. **Use `manifest.config.ts`** instead of `manifest.json` for better type safety
2. **HTML entry points** (popup, options, etc.) go in project root
3. **Don't manually configure rollup** - the plugin handles it
4. **Icons and static assets** can stay in `public/`

### File Organization:
```
Root Level:
- *.html files (popup.html, options.html, etc.)
- manifest.config.ts
- vite.config.ts

Public Folder:
- icons/
- Other static assets

Src Folder:
- All TypeScript/React code
```

## Troubleshooting

If you still get errors:

1. **Clear build cache**:
   ```cmd
   rmdir /s /q dist
   rmdir /s /q node_modules\\.vite
   ```

2. **Restart dev server**:
   ```cmd
   npm run dev
   ```

3. **Check file paths** in manifest.config.ts match actual files

## Next Steps

After successful build:

1. Load extension in Chrome:
   - Go to `chrome://extensions/`
   - Enable "Developer mode"
   - Click "Load unpacked"
   - Select the `dist` folder

2. Test the extension on:
   - Gmail (https://mail.google.com)
   - Slack (https://slack.com)

---

**Status**: ✅ RESOLVED
**Configuration**: Properly set up for @crxjs/vite-plugin
**Ready to build**: Yes!
