from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from datetime import datetime
import re

class SymptomRequest(BaseModel):
    symptoms: str = Field(..., min_length=5, max_length=2000)
    age_range: Optional[str] = None
    gender: Optional[str] = None
    duration: Optional[str] = None

    @validator('symptoms')
    def validate_symptoms(cls, v):
        if not v or len(v.strip()) < 5:
            raise ValueError('Symptoms must be at least 5 characters long')
        return re.sub(r'[<>"]', '', v.strip())

class Condition(BaseModel):
    name: str
    description: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    severity: str

class SymptomResponse(BaseModel):
    session_id: str
    conditions: List[Dict[str, Any]]
    recommendations: List[str]
    urgency_level: str
    confidence_score: float
    emergency_detected: bool
    reasoning: str
    disclaimer: str
    timestamp: datetime

class HistoryResponse(BaseModel):
    session_id: str
    original_query: Dict[str, Any]
    analysis_result: Optional[Dict[str, Any]]
    timestamp: datetime
