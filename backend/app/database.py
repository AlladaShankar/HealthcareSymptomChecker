from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Boolean, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./symptom_checker.db")

if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class SymptomQuery(Base):
    __tablename__ = "symptom_queries"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(36), unique=True, index=True)
    symptoms = Column(Text, nullable=False)
    age_range = Column(String(20), nullable=True)
    gender = Column(String(20), nullable=True)
    duration = Column(String(50), nullable=True)
    timestamp = Column(DateTime, nullable=False)

class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(36), index=True)
    conditions = Column(Text, nullable=False)
    recommendations = Column(Text, nullable=False)
    urgency_level = Column(String(20), nullable=False)
    confidence_score = Column(Float, nullable=False)
    emergency_detected = Column(Boolean, default=False)
    llm_reasoning = Column(Text, nullable=True)
    timestamp = Column(DateTime, nullable=False)
