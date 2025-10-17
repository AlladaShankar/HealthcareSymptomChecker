from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import openai
import os
from datetime import datetime
import logging
import uuid
import json
import nltk  # Import nltk for dictionary check
from typing import List, Optional

from .database import SessionLocal, engine, Base
from .models import SymptomQuery, AnalysisResult
from .schemas import SymptomRequest, SymptomResponse, HistoryResponse
from .llm_service import LLMReasoningService
from .symptom_analyzer import SymptomAnalyzer

# Ensure you have downloaded the words corpus once on your machine:
# import nltk
# nltk.download('words')

ENGLISH_WORDS = set(nltk.corpus.words.words())

def contains_real_english_words(text: str) -> bool:
    tokens = [w.lower() for w in text.split() if w.isalpha()]
    if not tokens:
        return False
    real_count = sum(1 for w in tokens if w in ENGLISH_WORDS)
    return real_count >= max(1, len(tokens) // 2)  # At least half should be real words

Base.metadata.create_all(bind=engine)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Healthcare Symptom Checker API",
    description="AI-powered symptom analysis with LLM reasoning and query history",
    version="2.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

llm_service = LLMReasoningService()
symptom_analyzer = SymptomAnalyzer()

@app.get("/api/")
async def root():
    return {
        "message": "Healthcare Symptom Checker API v2.0",
        "status": "operational",
        "features": [
            "LLM-powered symptom analysis",
            "Query history tracking",
            "Advanced reasoning engine",
            "Emergency detection"
        ],
        "disclaimer": "For educational purposes only - not medical advice"
    }

@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": str(datetime.now()),
        "database": "connected",
        "llm_service": "ready"
    }

@app.post("/api/analyze-symptoms")
async def analyze_symptoms(
    request: SymptomRequest,
    db: Session = Depends(get_db)
):
    try:
        session_id = str(uuid.uuid4())
        if not request.symptoms or len(request.symptoms.strip()) < 5:
            raise HTTPException(
                status_code=400,
                detail="Please provide a detailed description of symptoms"
            )
        if not contains_real_english_words(request.symptoms):
            raise HTTPException(
                status_code=400,
                detail="Please enter a valid symptom description using real English words."
            )
        logger.info(f"Processing symptom analysis for session: {session_id}")
        db_query = SymptomQuery(
            session_id=session_id,
            symptoms=request.symptoms,
            age_range=request.age_range,
            gender=request.gender,
            duration=request.duration,
            timestamp=datetime.now()
        )
        db.add(db_query)
        db.commit()
        try:
            llm_response = await llm_service.analyze_symptoms(request, session_id)
        except Exception as e:
            logger.warning(f"LLM service unavailable, using fallback: {str(e)}")
            llm_response = symptom_analyzer.create_fallback_analysis(request.symptoms)
        emergency_detected = symptom_analyzer.detect_emergency(request.symptoms)
        if emergency_detected and not llm_response.get('emergency_detected', False):
            llm_response['urgency_level'] = "emergency"
            llm_response['emergency_detected'] = True
            llm_response['recommendations'].insert(0,
                                                    "🚨 EMERGENCY: Call 911 or your local emergency services immediately")
        db_result = AnalysisResult(
            session_id=session_id,
            conditions=json.dumps(llm_response.get('conditions', [])),
            recommendations=json.dumps(llm_response.get('recommendations', [])),
            urgency_level=llm_response.get('urgency_level', 'moderate'),
            confidence_score=llm_response.get('confidence_score', 0.5),
            emergency_detected=llm_response.get('emergency_detected', False),
            llm_reasoning=llm_response.get('reasoning', ''),
            timestamp=datetime.now()
        )
        db.add(db_result)
        db.commit()
        response = {
            "session_id": session_id,
            "conditions": llm_response.get('conditions', []),
            "recommendations": llm_response.get('recommendations', []),
            "urgency_level": llm_response.get('urgency_level', 'moderate'),
            "confidence_score": llm_response.get('confidence_score', 0.5),
            "emergency_detected": llm_response.get('emergency_detected', False),
            "reasoning": llm_response.get('reasoning', ''),
            "disclaimer": llm_response.get('disclaimer', 'This analysis is for educational purposes only.'),
            "timestamp": str(datetime.now())
        }
        logger.info(f"Successfully completed analysis for session: {session_id}")
        return JSONResponse(content=response)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in symptom analysis: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={"detail": "Unable to analyze symptoms. Please try again."}
        )


@app.get("/api/history/{session_id}")
async def get_session_history(session_id: str, db: Session = Depends(get_db)):
    try:
        query = db.query(SymptomQuery).filter(
            SymptomQuery.session_id == session_id
        ).first()
        if not query:
            raise HTTPException(status_code=404, detail="Session not found")
        result = db.query(AnalysisResult).filter(
            AnalysisResult.session_id == session_id
        ).first()
        response = {
            "session_id": session_id,
            "original_query": {
                "symptoms": query.symptoms,
                "age_range": query.age_range,
                "duration": query.duration,
                "timestamp": str(query.timestamp)
            },
            "analysis_result": {
                "conditions": json.loads(result.conditions) if result else [],
                "recommendations": json.loads(result.recommendations) if result else [],
                "urgency_level": result.urgency_level if result else "unknown"
            } if result else None,
            "timestamp": str(query.timestamp)
        }
        return JSONResponse(content=response)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving history: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={"detail": "Failed to retrieve history"}
        )


@app.get("/api/analytics/summary")
async def get_analytics_summary(db: Session = Depends(get_db)):
    try:
        total_queries = db.query(SymptomQuery).count()
        emergency_cases = db.query(AnalysisResult).filter(
            AnalysisResult.emergency_detected == True
        ).count()
        return {
            "total_queries": total_queries,
            "emergency_cases": emergency_cases,
            "emergency_rate": emergency_cases / total_queries if total_queries > 0 else 0
        }
    except Exception as e:
        logger.error(f"Error getting analytics: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={"detail": "Failed to get analytics"}
        )


# Mount static files (frontend) -- THIS LINE MUST COME AT THE END
if os.path.exists("../frontend"):
    app.mount("/", StaticFiles(directory="../frontend", html=True), name="static")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
