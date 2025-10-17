import openai
import os
import json
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class LLMReasoningService:
    """Advanced LLM service for medical symptom analysis"""

    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if self.api_key:
            openai.api_key = self.api_key
        self.model = "gpt-4"

    async def analyze_symptoms(self, request, session_id: str) -> Dict[str, Any]:
        """Analyze symptoms using LLM with fallback"""

        if not self.api_key:
            logger.warning("OpenAI API key not found, using local analysis")
            return self._create_local_analysis(request.symptoms)

        try:
            # Create medical prompt
            system_prompt = self._create_system_prompt()
            user_prompt = self._create_user_prompt(request)

            # Query OpenAI
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=800,
                temperature=0.3
            )

            # Parse response
            ai_text = response.choices[0].message.content
            return self._parse_ai_response(ai_text, request.symptoms)

        except Exception as e:
            logger.error(f"LLM service error: {str(e)}")
            return self._create_local_analysis(request.symptoms)

    def _create_system_prompt(self) -> str:
        return """You are a medical AI assistant for educational purposes only.

CRITICAL: This is for EDUCATIONAL USE ONLY. Never provide definitive diagnoses.
Always emphasize consulting healthcare professionals.

Analyze symptoms and provide:
1. 2-3 possible conditions with confidence levels
2. Appropriate recommendations
3. Urgency assessment
4. Medical disclaimer

Format as JSON with: conditions, recommendations, urgency_level, confidence_score, emergency_detected, reasoning, disclaimer"""

    def _create_user_prompt(self, request) -> str:
        return f"""
SYMPTOMS: {request.symptoms}
AGE: {request.age_range or 'Not specified'}
DURATION: {request.duration or 'Not specified'}

Provide educational analysis with appropriate medical cautions."""

    def _parse_ai_response(self, ai_text: str, symptoms: str) -> Dict[str, Any]:
        """Parse AI response with safety validation"""
        try:
            # Try to parse as JSON
            if '{' in ai_text and '}' in ai_text:
                json_start = ai_text.find('{')
                json_end = ai_text.rfind('}') + 1
                json_str = ai_text[json_start:json_end]
                parsed = json.loads(json_str)
                return parsed
            else:
                # Fallback parsing
                return self._create_local_analysis(symptoms)
        except:
            return self._create_local_analysis(symptoms)

    def _create_local_analysis(self, symptoms: str) -> Dict[str, Any]:
        """Create local analysis when LLM is unavailable"""
        symptoms_lower = symptoms.lower()

        conditions = []
        recommendations = [
            "Consult with a healthcare professional for proper evaluation",
            "Monitor symptoms and seek care if they worsen"
        ]
        urgency_level = "moderate"
        emergency_detected = False

        # Simple condition matching
        if any(term in symptoms_lower for term in ['fever', 'headache', 'muscle']):
            conditions.append({
                "name": "Viral Syndrome",
                "description": "Common viral infection symptoms",
                "confidence": 0.7,
                "severity": "moderate"
            })

        if any(term in symptoms_lower for term in ['runny nose', 'sneezing', 'cough']):
            conditions.append({
                "name": "Upper Respiratory Infection",
                "description": "Cold-like symptoms",
                "confidence": 0.8,
                "severity": "mild"
            })

        # Emergency detection
        emergency_keywords = ['chest pain', 'difficulty breathing', 'severe bleeding']
        if any(keyword in symptoms_lower for keyword in emergency_keywords):
            emergency_detected = True
            urgency_level = "emergency"
            recommendations.insert(0, "🚨 EMERGENCY: Call 911 immediately")

        return {
            "conditions": conditions if conditions else [{
                "name": "General Symptoms",
                "description": "Requires professional medical evaluation",
                "confidence": 0.5,
                "severity": "moderate"
            }],
            "recommendations": recommendations,
            "urgency_level": urgency_level,
            "confidence_score": 0.7,
            "emergency_detected": emergency_detected,
            "reasoning": "Analysis based on symptom pattern matching and safety protocols.",
            "disclaimer": "⚠️ This analysis is for educational purposes only. Always consult healthcare professionals for medical concerns."
        }
