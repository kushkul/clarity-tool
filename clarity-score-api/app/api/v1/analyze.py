from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.schemas import AnalyzeRequest, AnalyzeResponse
from app.core.scoring import ScoringEngine
from app.dependencies import get_db, get_current_user_optional, rate_limit
from app.config import settings
from app.services.cache_service import CacheService
import time
import hashlib

router = APIRouter()
scoring_engine = ScoringEngine()
cache_service = CacheService()

@router.post("", response_model=AnalyzeResponse)
@rate_limit(requests_per_minute=settings.RATE_LIMIT_PER_MINUTE)
async def analyze_text(
    request: AnalyzeRequest,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user_optional)
):
    """
    Analyze text and return clarity score with feedback
    """
    start_time = time.time()
    
    # Check cache first
    text_hash = hashlib.sha256(request.text.encode()).hexdigest()
    cached_result = await cache_service.get(f"score:{text_hash}")
    
    if cached_result:
        cached_result["analysis_time_ms"] = int((time.time() - start_time) * 1000)
        return AnalyzeResponse(**cached_result)
    
    # Run analysis
    try:
        print(request.text)
        overall_score, breakdown, issues = scoring_engine.analyze_text(request.text)
        print(overall_score, breakdown, issues)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")
    
    # Determine threshold based on context
    threshold = settings.EXECUTIVE_SCORE_THRESHOLD if request.context == "executive" else settings.MIN_SCORE_THRESHOLD
    
    # Build response
    response = AnalyzeResponse(
        overall_score=overall_score,
        breakdown=breakdown,
        issues=issues,
        meets_threshold=overall_score >= threshold,
        required_threshold=threshold,
        can_send=overall_score >= threshold,
        analysis_time_ms=int((time.time() - start_time) * 1000)
    )
    
    # Cache result (30 min TTL)
    await cache_service.set(f"score:{text_hash}", response.model_dump(), ttl=1800)
    
    # Log to database (async, don't wait)
    # await log_analysis(db, current_user.id, text_hash, overall_score)
    
    return response

@router.post("/batch")
async def analyze_batch(
    texts: list[str],
    current_user = Depends(get_current_user_optional)
):
    """
    Analyze multiple texts in batch (for bulk imports)
    """
    results = []
    for text in texts[:50]:  # Limit to 50 per request
        overall_score, breakdown, issues = scoring_engine.analyze_text(text)
        results.append({
            "text_preview": text[:100],
            "score": overall_score,
            "meets_threshold": overall_score >= settings.MIN_SCORE_THRESHOLD
        })
    
    return {"results": results, "count": len(results)}