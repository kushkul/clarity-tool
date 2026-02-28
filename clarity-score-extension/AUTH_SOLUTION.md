# Authentication Issues - Complete Solution Guide

## Problem Analysis

Your extension cannot communicate with the API because:

1. **API requires authentication**: All `/analyze` endpoints need a JWT Bearer token
2. **Extension has no auth flow**: No login UI or token management
3. **No token storage**: Extension doesn't obtain or store tokens

## Current API Authentication Flow

```
POST /api/v1/auth/token
  ↓
Returns JWT token
  ↓
Use in Authorization: Bearer <token>
  ↓
Access protected endpoints
```

## Solutions (Choose One)

### **Option 1: Quick Fix - Development Mode (Recommended for Testing)** ✅

Make the API allow unauthenticated requests in development.

#### Backend Changes:

**File: `app/dependencies.py`**

Add optional authentication:

```python
from typing import Optional

async def get_current_user_optional(
    token: Optional[str] = Depends(oauth2_scheme)
) -> Optional[dict]:
    """Get current user, but allow None for development"""
    if not token:
        return {"email": "anonymous@dev.local", "id": 0}
    
    try:
        payload = jwt.decode(
            token, 
            settings.SECRET_KEY, 
            algorithms=[settings.JWT_ALGORITHM]
        )
        email: str = payload.get("sub")
        return {"email": email, "id": 1}
    except JWTError:
        # In development, allow anonymous access
        if settings.DEBUG:
            return {"email": "anonymous@dev.local", "id": 0}
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )
```

**File: `app/api/v1/analyze.py`**

Change dependency:

```python
from app.dependencies import get_current_user_optional

@router.post("", response_model=AnalyzeResponse)
@rate_limit(requests_per_minute=settings.RATE_LIMIT_PER_MINUTE)
async def analyze_text(
    request: AnalyzeRequest,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user_optional)  # ← Changed
):
```

---

### **Option 2: Add Login to Extension (Production-Ready)** 🔐

Add a complete authentication flow to your extension.

#### Step 1: Create Login UI Component

**File: `src/popup/Login.tsx`**

```typescript
import React, { useState } from 'react';
import { apiClient } from '../background/api';

export const Login: React.FC<{ onLoginSuccess: () => void }> = ({ onLoginSuccess }) => {
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    const handleLogin = async (e: React.FormEvent) => {
        e.preventDefault();
        setLoading(true);
        setError('');

        try {
            // Call login API
            const response = await fetch(`${import.meta.env.VITE_API_BASE_URL}/auth/token`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
                body: new URLSearchParams({
                    username: email,
                    password: password
                })
            });

            if (!response.ok) {
                throw new Error('Login failed');
            }

            const data = await response.json();
            
            // Store token
            await chrome.storage.local.set({ auth_token: data.access_token });
            
            onLoginSuccess();
        } catch (err) {
            setError('Invalid credentials');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="w-80 p-6 bg-white">
            <h2 className="text-xl font-bold mb-4">Login to Clarity Score</h2>
            
            {error && (
                <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded text-sm text-red-700">
                    {error}
                </div>
            )}

            <form onSubmit={handleLogin}>
                <div className="mb-4">
                    <label className="block text-sm font-medium mb-1">Email</label>
                    <input
                        type="email"
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        className="w-full px-3 py-2 border rounded"
                        required
                    />
                </div>

                <div className="mb-4">
                    <label className="block text-sm font-medium mb-1">Password</label>
                    <input
                        type="password"
                        value={password}
                        onChange={(e) => setPassword(e.target.value)}
                        className="w-full px-3 py-2 border rounded"
                        required
                    />
                </div>

                <button
                    type="submit"
                    disabled={loading}
                    className="w-full py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:opacity-50"
                >
                    {loading ? 'Logging in...' : 'Login'}
                </button>
            </form>
        </div>
    );
};
```

#### Step 2: Update Popup to Check Auth

**File: `src/popup/Popup.tsx`** (add at the top)

```typescript
import { Login } from './Login';

export const Popup: React.FC = () => {
    const [isAuthenticated, setIsAuthenticated] = useState(false);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        checkAuth();
    }, []);

    const checkAuth = async () => {
        const result = await chrome.storage.local.get('auth_token');
        setIsAuthenticated(!!result.auth_token);
        setLoading(false);
    };

    if (loading) {
        return <LoadingState />;
    }

    if (!isAuthenticated) {
        return <Login onLoginSuccess={() => setIsAuthenticated(true)} />;
    }

    // ... rest of your existing Popup component
};
```

#### Step 3: Add Logout Functionality

```typescript
const handleLogout = async () => {
    await chrome.storage.local.remove('auth_token');
    setIsAuthenticated(false);
};

// Add logout button in your header
<button onClick={handleLogout} className="text-sm text-gray-600">
    Logout
</button>
```

---

### **Option 3: Use API Key Instead of JWT** 🔑

Simpler authentication using API keys.

#### Backend: Add API Key Support

**File: `app/dependencies.py`**

```python
from fastapi import Header

async def verify_api_key(x_api_key: str = Header(None)):
    """Verify API key from header"""
    if not x_api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key required"
        )
    
    # In production: verify against database
    # For development: accept any key
    if settings.DEBUG or x_api_key == settings.DEV_API_KEY:
        return {"email": "api_user@clarityscore.com", "id": 1}
    
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid API key"
    )
```

#### Extension: Use API Key

**File: `.env.local`**

```env
VITE_API_KEY=dev_api_key_12345
```

**File: `src/background/api.ts`**

```typescript
async analyze(request: AnalyzeRequest): Promise<AnalyzeResponse> {
    const response = await fetch(`${API_BASE_URL}/analyze`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-API-Key': import.meta.env.VITE_API_KEY  // ← Add API key
        },
        body: JSON.stringify(request)
    });
    // ...
}
```

---

## Recommended Approach

**For Development/Testing**: Use **Option 1** (Optional Auth)
- Fastest to implement
- No UI changes needed
- Easy to test

**For Production**: Use **Option 2** (Full Login Flow)
- Secure user authentication
- Proper token management
- Better user experience

**For Simple Deployments**: Use **Option 3** (API Keys)
- Simple to implement
- Good for internal tools
- No login UI needed

---

## Quick Implementation Steps

### If choosing Option 1 (Recommended for now):

1. **Update backend** `app/dependencies.py`:
   - Add `get_current_user_optional` function
   
2. **Update** `app/api/v1/analyze.py`:
   - Change `Depends(get_current_user)` to `Depends(get_current_user_optional)`

3. **Restart API server**:
   ```bash
   uvicorn app.main:app --reload
   ```

4. **Test extension**: Should now work without authentication!

---

## Testing Authentication

### Test if API allows unauthenticated requests:

```bash
curl -X POST http://localhost:8000/api/v1/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "This is a test message", "context": "email"}'
```

**Expected**: Should return analysis results without 401 error

---

## Next Steps

1. Choose which option to implement
2. Make the backend changes
3. Test with curl/Postman
4. Test with extension
5. (Optional) Add login UI for production

Would you like me to implement any of these options for you?
