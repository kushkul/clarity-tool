from pydantic import BaseModel, Field, field_validator
from typing import List, Dict, Optional
from datetime import datetime

class AnalyzeRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=10000)
    context: Optional[str] = Field(None, description="email|slack|doc")
    user_id: Optional[str] = None
    
    @field_validator('text')
    @classmethod
    def text_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Text cannot be empty or only whitespace")
        return v.strip()

class Issue(BaseModel):
    type: str  # "passive_voice", "hedge_words", etc.
    severity: str  # "high", "medium", "low"
    message: str
    location: Optional[Dict[str, int]] = None  # {"start": 0, "end": 10}
    suggestion: Optional[str] = None

class ScoreBreakdown(BaseModel):
    clarity: float = Field(..., ge=0, le=100)
    directness: float = Field(..., ge=0, le=100)
    action_orientation: float = Field(..., ge=0, le=100)
    structure: float = Field(..., ge=0, le=100)

class AnalyzeResponse(BaseModel):
    overall_score: float = Field(..., ge=0, le=100)
    breakdown: ScoreBreakdown
    issues: List[Issue]
    meets_threshold: bool
    required_threshold: int
    can_send: bool
    analysis_time_ms: int

class UserCreate(BaseModel):
    email: str
    password: str
    org_id: str
    
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"