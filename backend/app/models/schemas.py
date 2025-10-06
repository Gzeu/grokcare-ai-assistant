from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Optional

class HealthCheckResponse(BaseModel):
    status: str
    timestamp: datetime
    message: str
    version: str = "1.0.0"

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000, description="User's medical question")
    language: str = Field(default="en", pattern="^(en|ro)$", description="Language: en for English, ro for Romanian")
    context: Optional[str] = Field(None, description="Additional context for the conversation")

class ChatResponse(BaseModel):
    response: str
    language: str
    timestamp: datetime
    conversation_id: Optional[str] = None

class AnalysisRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Medical text to analyze")
    context: str = Field(default="", description="Additional medical context")
    language: str = Field(default="en", pattern="^(en|ro)$")
    analysis_type: str = Field(default="general", description="Type of analysis: general, lab_results, prescription")

class MedicalAnalysis(BaseModel):
    summary: str = Field(description="Brief overview of the medical findings")
    key_findings: List[str] = Field(description="Important medical observations")
    recommendations: List[str] = Field(description="Health recommendations")
    next_steps: List[str] = Field(description="Suggested next actions")
    urgency_level: str = Field(default="normal", description="Urgency: low, normal, high, urgent")
    confidence_score: float = Field(default=0.8, ge=0.0, le=1.0, description="AI confidence in analysis")

class AnalysisResponse(BaseModel):
    summary: str
    key_findings: List[str]
    recommendations: List[str]
    next_steps: List[str]
    urgency_level: str
    confidence_score: float
    disclaimer: str
    language: str
    timestamp: datetime

class ImageAnalysisResponse(BaseModel):
    extracted_text: str
    analysis: AnalysisResponse
    ocr_confidence: float = Field(ge=0.0, le=1.0, description="OCR extraction confidence")

class ResearchRequest(BaseModel):
    query: str = Field(..., min_length=3, max_length=200, description="Medical research query")
    max_results: int = Field(default=5, ge=1, le=10)
    language: str = Field(default="en")
    focus_area: str = Field(default="general", description="Focus: general, treatment, diagnosis, prevention")

class ResearchResult(BaseModel):
    title: str
    url: str
    content: str
    score: float
    source_type: str = Field(description="Source type: journal, medical_site, government")
    published_date: Optional[str] = None

class ResearchResponse(BaseModel):
    query: str
    results: List[ResearchResult]
    summary: str
    total_sources: int
    research_quality_score: float = Field(ge=0.0, le=1.0)
    timestamp: datetime

class UserFeedback(BaseModel):
    response_id: str
    rating: int = Field(ge=1, le=5, description="Rating from 1-5")
    feedback_text: Optional[str] = None
    improvement_suggestions: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)
