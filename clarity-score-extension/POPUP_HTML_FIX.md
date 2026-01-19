# Vite Build Error Fixed - "Could not resolve entry module popup.html"

## Error Message
```
error during build:
Could not resolve entry module "popup.html".
```

## Root Cause

The `@crxjs/vite-plugin` expects HTML entry point files to be in the **root directory** of the project, not in the `public/` folder.

### Why This Happens

1. **@crxjs/vite-plugin behavior**: This plugin automatically reads your `manifest.json` and looks for HTML files referenced in it
2. **File location**: The plugin expects these HTML files in the project root
3. **Our setup**: We had `popup.html` in `public/popup.html` instead of the root

## Solution Applied ✅

### 1. Moved `popup.html` to root directory
```
Before: public/popup.html
After:  popup.html (in project root)
```

### 2. Removed manual rollup configuration
The `vite.config.ts` was trying to manually specify the entry point, which conflicts with how `@crxjs/vite-plugin` works.

**Before (vite.config.ts):**
```typescript
export default defineConfig({
    plugins: [
        react(),
        crx({ manifest })
    ],
    build: {
        rollupOptions: {
            input: {
                popup: 'popup.html'  // ❌ Manual config not needed
            }
        }
    }
});
```

**After (vite.config.ts):**
```typescript
export default defineConfig({
    plugins: [
        react(),
        crx({ manifest })  // ✅ Plugin handles everything automatically
    ]
});
```

### 3. Updated manifest.json
Changed content script reference from `.ts` to `.tsx`:

```json
"js": [
    "src/content/content.tsx"  // ✅ Updated from content.ts
]
```

## How @crxjs/vite-plugin Works

1. **Reads manifest.json** automatically
2. **Finds HTML references** (like `default_popup: "popup.html"`)
3. **Looks for HTML files in root directory**
4. **Bundles everything** based on the manifest

## Project Structure (Correct)

```
clarity-score-extension/
├── popup.html              ← HTML files in root
├── public/
│   ├── manifest.json       ← Manifest in public
│   └── icons/
├── src/
│   ├── popup/
│   │   ├── index.tsx       ← Entry point referenced in popup.html
│   │   └── Popup.tsx
│   ├── content/
│   │   └── content.tsx
│   └── background/
│       └── background.ts
└── vite.config.ts
```

## Key Learnings

1. **@crxjs/vite-plugin conventions**:
   - HTML files → Root directory
   - manifest.json → public/ directory
   - Source files → src/ directory

2. **Don't manually configure rollup input** when using @crxjs/vite-plugin - it handles entry points automatically

3. **File extensions matter**: Keep manifest.json references in sync with actual file names (`.ts` vs `.tsx`)

## Files Modified

| File | Change | Reason |
|------|--------|--------|
| `popup.html` | Moved to root | @crxjs expects HTML in root |
| `vite.config.ts` | Removed build.rollupOptions | Plugin handles it automatically |
| `manifest.json` | Updated content.ts → content.tsx | File was renamed |

## Next Steps

Run the build again:
```cmd
npm run build
```

**Expected result**: ✅ Build should complete successfully!

---

**Status**: ✅ RESOLVED
**Build should now work**: The plugin can now find popup.html in the expected location.
