#!/usr/bin/env python3
"""
Test script for Healthcare Symptom Checker application
"""
import requests
import json
import time
from datetime import datetime

API_BASE_URL = "http://localhost:8000/api"

def test_health_check():
    """Test API health endpoint"""
    print("🏥 Testing Health Check...")
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Status: {data.get('status')}")
            print(f"   ✅ Database: {data.get('database')}")
            return True
        else:
            print(f"   ❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Connection error: {str(e)}")
        return False

def test_symptom_analysis():
    """Test symptom analysis endpoint"""
    print("\n🔍 Testing Symptom Analysis...")

    test_cases = [
        {
            "symptoms": "I have a fever, headache, and muscle aches for 2 days",
            "age_range": "25-35",
            "duration": "2 days",
            "description": "Common viral symptoms"
        },
        {
            "symptoms": "severe chest pain and difficulty breathing",
            "description": "Emergency symptoms test"
        },
        {
            "symptoms": "runny nose, sneezing, mild cough",
            "description": "Mild cold symptoms"
        }
    ]

    for i, case in enumerate(test_cases):
        print(f"\n   Test {i+1}: {case['description']}")
        try:
            response = requests.post(
                f"{API_BASE_URL}/analyze-symptoms",
                json={
                    "symptoms": case["symptoms"],
                    "age_range": case.get("age_range"),
                    "duration": case.get("duration")
                },
                timeout=30
            )

            if response.status_code == 200:
                result = response.json()
                print(f"   ✅ Analysis completed")
                print(f"   ✅ Session ID: {result.get('session_id', 'N/A')[:8]}...")
                print(f"   ✅ Conditions found: {len(result.get('conditions', []))}")
                print(f"   ✅ Urgency: {result.get('urgency_level', 'N/A')}")
                print(f"   ✅ Emergency detected: {result.get('emergency_detected', False)}")

                # Show first condition if available
                conditions = result.get('conditions', [])
                if conditions:
                    first_condition = conditions[0]
                    confidence = first_condition.get('confidence', 0)
                    print(f"   📋 Top condition: {first_condition.get('name', 'N/A')} ({confidence:.0%} confidence)")

            else:
                print(f"   ❌ Analysis failed: {response.status_code}")
                print(f"   ❌ Error: {response.text[:100]}...")

        except Exception as e:
            print(f"   ❌ Request error: {str(e)}")

def test_analytics():
    """Test analytics endpoint"""
    print("\n📊 Testing Analytics...")
    try:
        response = requests.get(f"{API_BASE_URL}/analytics/summary", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Total queries: {data.get('total_queries', 0)}")
            print(f"   ✅ Emergency cases: {data.get('emergency_cases', 0)}")
            print(f"   ✅ Emergency rate: {data.get('emergency_rate', 0):.1%}")
        else:
            print(f"   ❌ Analytics failed: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Analytics error: {str(e)}")

def main():
    """Run comprehensive application test"""
    print("=" * 60)
    print("🧪 HEALTHCARE SYMPTOM CHECKER - APPLICATION TEST")
    print("=" * 60)

    # Test health check first
    if not test_health_check():
        print("\n❌ Application is not running or not accessible")
        print("   Make sure to start the server first:")
        print("   python run_local.py")
        return

    # Test symptom analysis
    test_symptom_analysis()

    # Test analytics
    test_analytics()

    print("\n" + "=" * 60)
    print("✅ APPLICATION TEST COMPLETED")
    print("=" * 60)
    print("🌐 Frontend available at: http://localhost:8000")
    print("📚 API documentation at: http://localhost:8000/api/docs")

if __name__ == "__main__":
    main()
