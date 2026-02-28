from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from app.config import settings
from app.models.database import Base

# Database setup
engine = create_async_engine(settings.DATABASE_URL, echo=settings.DEBUG)
async_session = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

async def get_db() -> AsyncSession:
    """Get database session"""
    async with async_session() as session:
        yield session

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token")

async def get_current_user(token: str = Depends(oauth2_scheme)):
    """Get current authenticated user from JWT token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(
            token, 
            settings.SECRET_KEY, 
            algorithms=[settings.JWT_ALGORITHM]
        )
        email: str = payload.get("sub")
        
        if email is None:
            raise credentials_exception
        
        # In production: fetch user from database
        return {"email": email, "id": 1}
        
    except JWTError:
        raise credentials_exception

async def get_current_user_optional(token: str = Depends(oauth2_scheme)):
    """Get current user, but allow anonymous access in development"""
    if not token:
        # Allow anonymous access in development
        return {"email": "anonymous@dev.local", "id": 0}
    
    try:
        payload = jwt.decode(
            token, 
            settings.SECRET_KEY, 
            algorithms=[settings.JWT_ALGORITHM]
        )
        email: str = payload.get("sub")
        
        if email is None:
            # In development, allow anonymous
            if settings.DEBUG:
                return {"email": "anonymous@dev.local", "id": 0}
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials"
            )
        
        return {"email": email, "id": 1}
        
    except JWTError:
        # In development, allow anonymous access
        if settings.DEBUG:
            return {"email": "anonymous@dev.local", "id": 0}
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )

# Rate limiting dependency
from functools import wraps
from time import time

rate_limit_store = {}

def rate_limit(requests_per_minute: int):
    """Rate limiting decorator"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Get current user from kwargs
            current_user = kwargs.get('current_user', {})
            user_id = current_user.get('id', 'anonymous')
            
            current_time = time()
            key = f"{user_id}:{func.__name__}"
            
            # Clean old entries
            if key in rate_limit_store:
                rate_limit_store[key] = [
                    t for t in rate_limit_store[key] 
                    if current_time - t < 60
                ]
            else:
                rate_limit_store[key] = []
            
            # Check rate limit
            if len(rate_limit_store[key]) >= requests_per_minute:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Rate limit exceeded. Please try again later."
                )
            
            # Add current request
            rate_limit_store[key].append(current_time)
            
            return await func(*args, **kwargs)
        
        return wrapper
    return decorator