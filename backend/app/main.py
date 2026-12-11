
from fastapi import FastAPI

app = FastAPI(
    title="CodeMind AI",
    description="AI Powered Code Review and Bug Detection Platform",
    version="1.0.0"
)

@app.get("/")
def home():
    return {
        "message": "Welcome to CodeMind AI!",
        "status": "Backend is running successfully"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
