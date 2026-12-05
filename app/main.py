
from fastapi import FastAPI

app = FastAPI(
    title="Intelligent Customer Support Automation",
    description="AI-powered customer support system using LangChain and LangGraph",
    version="1.0.0"
)

@app.get("/")
def home():
    return {
        "message": "Customer Support AI Agent is running!",
        "status": "success"
    }

@app.get("/health")
def health():
    return {
        "status": "healthy"
    }