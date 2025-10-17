# Healthcare Symptom Checker

An AI-powered symptom analysis tool using FastAPI backend and modern frontend with LLM integration. It helps users understand possible health conditions, urgency levels, and recommend next steps based on natural language symptom input validated against English words.

## Features

- Natural language symptom input with English word validation
- AI-driven symptom analysis powered by Large Language Models (LLMs)
- Urgency level assessment and emergency detection alerts
- Possible conditions with confidence scores
- Personalized care recommendations
- User session and query history management
- REST API with Swagger docs
- Static frontend hosting support

## Prerequisites

- Python 3.9 or higher
- PostgreSQL or SQLite database
- NLTK word corpus (run `nltk.download('words')`)
