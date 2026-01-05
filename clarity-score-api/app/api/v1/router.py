from fastapi import APIRouter
from app.api.v1 import analyze, auth, users, analytics

# Create main API router
api_router = APIRouter()

# Include sub-routers with their prefixes and tags
api_router.include_router(
    analyze.router,
    prefix="/analyze",
    tags=["Analysis"]
)

api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["Authentication"]
)

api_router.include_router(
    users.router,
    prefix="/users",
    tags=["Users"]
)

api_router.include_router(
    analytics.router,
    prefix="/analytics",
    tags=["Analytics"]
)