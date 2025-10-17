#!/usr/bin/env python3
"""
Local development server runner for Healthcare Symptom Checker
"""
import os
import sys
import subprocess
from pathlib import Path

def setup_environment():
    """Set up environment variables"""
    # Add backend to Python path
    backend_path = Path(__file__).parent / "backend"
    sys.path.insert(0, str(backend_path))

    # Set default environment variables
    os.environ.setdefault("DATABASE_URL", "sqlite:///./symptom_checker.db")
    os.environ.setdefault("LOG_LEVEL", "INFO")

    print("🔧 Environment configured")
    print(f"   Backend path: {backend_path}")
    print(f"   Database: {os.environ.get('DATABASE_URL')}")
    print(f"   OpenAI API: {'✅ Configured' if os.environ.get('OPENAI_API_KEY') else '❌ Not configured (will use fallback)'}")

def install_dependencies():
    """Install required dependencies"""
    requirements_file = Path(__file__).parent / "backend" / "requirements.txt"

    if requirements_file.exists():
        print("📦 Installing dependencies...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(requirements_file)], 
                      check=True)
        print("✅ Dependencies installed")
    else:
        print("❌ Requirements file not found")
        return False
    return True

def start_server():
    """Start the FastAPI server"""
    print("🚀 Starting Healthcare Symptom Checker...")
    print("   Frontend: http://localhost:8000")
    print("   API Docs: http://localhost:8000/api/docs")
    print("   Health Check: http://localhost:8000/api/health")
    print()

    try:
        # Change to backend directory
        os.chdir(Path(__file__).parent / "backend")

        # Start uvicorn server
        subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "app.main:app", 
            "--host", "0.0.0.0", 
            "--port", "8000",
            "--reload"
        ], check=True)

    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Error starting server: {e}")

def main():
    """Main function"""
    print("=" * 60)
    print("🏥 HEALTHCARE SYMPTOM CHECKER - LOCAL SETUP")
    print("=" * 60)

    # Setup environment
    setup_environment()

    # Install dependencies
    if not install_dependencies():
        return

    # Start server
    start_server()

if __name__ == "__main__":
    main()
