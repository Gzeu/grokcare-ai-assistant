from fastapi import APIRouter
from app.models.schemas import HealthCheckResponse
from datetime import datetime

router = APIRouter(prefix="/api", tags=["Health"])

@router.get("/health", response_model=HealthCheckResponse)
async def health_check():
    """Health check endpoint for monitoring"""
    return HealthCheckResponse(
        status="healthy",
        timestamp=datetime.now(),
        message="GroqCare AI Backend is running smoothly! 🏥🤖",
        version="1.0.0"
    )

@router.get("/status")
async def detailed_status():
    """Detailed status for debugging"""
    return {
        "service": "GroqCare AI",
        "status": "operational",
        "version": "1.0.0",
        "features": [
            "Medical Consultations",
            "Lab Result Analysis",
            "Medical Research",
            "Multilingual Support (EN/RO)",
            "Document OCR with Grok Vision"
        ],
        "ai_model": "Grok Beta (xAI)",
        "research_engine": "Tavily AI",
        "timestamp": datetime.now()
    }
