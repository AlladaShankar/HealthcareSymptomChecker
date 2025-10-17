import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class SymptomAnalyzer:
    """Local symptom analysis utility"""

    def __init__(self):
        self.emergency_keywords = [
            'chest pain', 'difficulty breathing', 'severe bleeding',
            'unconscious', 'stroke', 'heart attack', 'severe burn'
        ]

        self.serious_keywords = [
            'high fever', 'persistent vomiting', 'severe headache',
            'vision problems', 'difficulty swallowing'
        ]

    def detect_emergency(self, symptoms: str) -> bool:
        """Detect emergency symptoms"""
        symptoms_lower = symptoms.lower()
        return any(keyword in symptoms_lower for keyword in self.emergency_keywords)

    def assess_severity(self, symptoms: str) -> str:
        """Assess symptom severity"""
        symptoms_lower = symptoms.lower()

        if self.detect_emergency(symptoms):
            return 'emergency'
        elif any(keyword in symptoms_lower for keyword in self.serious_keywords):
            return 'high'
        else:
            return 'moderate'

    def create_fallback_analysis(self, symptoms: str) -> Dict[str, Any]:
        """Create fallback analysis when LLM is unavailable"""
        return {
            "conditions": [{
                "name": "General Symptoms",
                "description": "Professional medical evaluation recommended",
                "confidence": 0.5,
                "severity": "moderate"
            }],
            "recommendations": [
                "Consult healthcare provider for proper evaluation",
                "Monitor symptoms carefully"
            ],
            "urgency_level": self.assess_severity(symptoms),
            "confidence_score": 0.5,
            "emergency_detected": self.detect_emergency(symptoms),
            "reasoning": "Local analysis - professional medical consultation recommended",
            "disclaimer": "This is for educational purposes only. Consult healthcare professionals."
        }
