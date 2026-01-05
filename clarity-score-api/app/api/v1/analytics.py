from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta
from typing import Optional
from app.dependencies import get_db, get_current_user

router = APIRouter()

@router.get("/summary")
async def get_analytics_summary(
    days: int = Query(default=30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get analytics summary for the specified time period"""
    # For MVP: return mock data
    return {
        "period_days": days,
        "total_analyses": 1250,
        "average_score": 76.5,
        "improvement_trend": 5.2,
        "messages_blocked": 85,
        "override_rate": 6.8,
        "most_common_issues": [
            {"type": "passive_voice", "count": 245},
            {"type": "hedge_words", "count": 189},
            {"type": "no_clear_ask", "count": 156}
        ]
    }

@router.get("/trends")
async def get_score_trends(
    days: int = Query(default=30, ge=7, le=90),
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get daily score trends"""
    # Generate mock trend data
    from random import randint
    
    trends = []
    base_date = datetime.now() - timedelta(days=days)
    
    for i in range(days):
        date = base_date + timedelta(days=i)
        trends.append({
            "date": date.strftime("%Y-%m-%d"),
            "average_score": randint(70, 85),
            "total_analyses": randint(20, 60)
        })
    
    return {"trends": trends, "period_days": days}

@router.get("/team-comparison")
async def get_team_comparison(
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Compare scores across team members"""
    return {
        "team_members": [
            {
                "user_id": 1,
                "name": "John Doe",
                "average_score": 82.5,
                "total_messages": 145,
                "improvement": 7.2
            },
            {
                "user_id": 2,
                "name": "Jane Smith",
                "average_score": 78.3,
                "total_messages": 132,
                "improvement": 4.5
            },
            {
                "user_id": 3,
                "name": "Bob Johnson",
                "average_score": 75.8,
                "total_messages": 98,
                "improvement": -1.2
            }
        ]
    }

@router.get("/export")
async def export_analytics(
    format: str = Query(default="csv", regex="^(csv|json|xlsx)$"),
    days: int = Query(default=30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Export analytics data"""
    return {
        "download_url": f"/api/v1/analytics/download/export_{datetime.now().strftime('%Y%m%d')}.{format}",
        "format": format,
        "records": 1250,
        "expires_at": (datetime.now() + timedelta(hours=1)).isoformat()
    }