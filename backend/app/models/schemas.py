from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import List, Optional, Dict, Any, Literal
from enum import Enum

class LanguageCode(str, Enum):
    """Supported languages"""
    ENGLISH = "en"
    ROMANIAN = "ro"

class UrgencyLevel(str, Enum):
    """Medical urgency levels"""
    LOW = "low"
    NORMAL = "normal" 
    HIGH = "high"
    URGENT = "urgent"
    EMERGENCY = "emergency"

class AnalysisType(str, Enum):
    """Types of medical analysis"""
    GENERAL = "general"
    LAB_RESULTS = "lab_results"
    PRESCRIPTION = "prescription"
    SYMPTOMS = "symptoms"
    IMAGING = "imaging"
    VITAL_SIGNS = "vital_signs"

class SourceType(str, Enum):
    """Research source types"""
    JOURNAL = "journal"
    MEDICAL_SITE = "medical_site"
    GOVERNMENT = "government"
    HOSPITAL = "hospital"
    ROMANIAN_INSTITUTION = "romanian_institution"
    OTHER = "other"

# Basic response models
class HealthCheckResponse(BaseModel):
    status: str
    timestamp: datetime
    message: str
    version: str = "1.0.0"
    system_info: Optional[Dict[str, Any]] = None

# Chat and consultation models
class ChatRequest(BaseModel):
    message: str = Field(
        ..., 
        min_length=1, 
        max_length=2000,
        description="User's medical question or concern"
    )
    language: LanguageCode = Field(
        default=LanguageCode.ENGLISH,
        description="Preferred response language"
    )
    context: Optional[str] = Field(
        None, 
        max_length=1000,
        description="Additional context or medical history"
    )
    patient_age: Optional[int] = Field(
        None, 
        ge=0, 
        le=150,
        description="Patient age for age-appropriate responses"
    )
    is_emergency: Optional[bool] = Field(
        default=False,
        description="Flag for emergency situations"
    )

class ChatResponse(BaseModel):
    response: str
    language: LanguageCode
    timestamp: datetime
    conversation_id: Optional[str] = None
    urgency_level: UrgencyLevel = UrgencyLevel.NORMAL
    contains_emergency_advice: bool = False
    follow_up_needed: bool = False
    romanian_resources: Optional[Dict[str, Any]] = None

# Medical analysis models
class AnalysisRequest(BaseModel):
    text: str = Field(
        ..., 
        min_length=1,
        max_length=10000,
        description="Medical text to analyze (lab results, prescription, etc.)"
    )
    context: str = Field(
        default="", 
        max_length=1000,
        description="Additional medical context"
    )
    language: LanguageCode = Field(default=LanguageCode.ENGLISH)
    analysis_type: AnalysisType = Field(
        default=AnalysisType.GENERAL,
        description="Specific type of medical analysis"
    )
    patient_demographics: Optional[Dict[str, Any]] = Field(
        None,
        description="Optional patient demographics for context"
    )

class MedicalAnalysis(BaseModel):
    """Core medical analysis structure"""
    summary: str = Field(description="Brief overview of medical findings")
    key_findings: List[str] = Field(
        description="Important medical observations and values"
    )
    recommendations: List[str] = Field(
        description="Health recommendations and lifestyle advice"
    )
    next_steps: List[str] = Field(
        description="Suggested medical actions and follow-ups"
    )
    urgency_level: UrgencyLevel = Field(
        default=UrgencyLevel.NORMAL,
        description="Medical urgency assessment"
    )
    confidence_score: float = Field(
        default=0.8, 
        ge=0.0, 
        le=1.0,
        description="AI confidence in analysis accuracy"
    )
    abnormal_values: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="List of abnormal lab values or findings"
    )
    normal_ranges: Dict[str, str] = Field(
        default_factory=dict,
        description="Reference ranges for lab values"
    )

class AnalysisResponse(BaseModel):
    summary: str
    key_findings: List[str]
    recommendations: List[str]
    next_steps: List[str]
    urgency_level: UrgencyLevel
    confidence_score: float
    abnormal_values: List[Dict[str, Any]]
    normal_ranges: Dict[str, str]
    disclaimer: str
    language: LanguageCode
    timestamp: datetime
    analysis_type: AnalysisType
    romanian_healthcare_guidance: Optional[Dict[str, Any]] = None

# Image analysis models
class ImageAnalysisResponse(BaseModel):
    extracted_text: str = Field(description="OCR extracted text from image")
    analysis: AnalysisResponse
    ocr_confidence: float = Field(
        ge=0.0, 
        le=1.0,
        description="OCR extraction confidence score"
    )
    image_quality_score: float = Field(
        default=0.8,
        ge=0.0,
        le=1.0,
        description="Quality score of input image"
    )
    processing_time: float = Field(
        description="Time taken to process image in seconds"
    )

# Research models
class ResearchRequest(BaseModel):
    query: str = Field(
        ..., 
        min_length=3, 
        max_length=200,
        description="Medical research query"
    )
    max_results: int = Field(
        default=5, 
        ge=1, 
        le=10,
        description="Maximum number of research results"
    )
    language: LanguageCode = Field(default=LanguageCode.ENGLISH)
    focus_area: str = Field(
        default="general",
        description="Research focus: treatment, diagnosis, prevention, etc."
    )
    include_romanian_sources: bool = Field(
        default=True,
        description="Include Romanian medical institutions in search"
    )
    date_filter: Optional[str] = Field(
        None,
        description="Filter by publication date (e.g., 'last_year', 'last_5_years')"
    )

class ResearchResult(BaseModel):
    title: str
    url: str
    content: str = Field(description="Excerpt or summary of content")
    score: float = Field(ge=0.0, le=1.0)
    source_type: SourceType
    published_date: Optional[str] = None
    authors: Optional[List[str]] = None
    journal_name: Optional[str] = None
    doi: Optional[str] = None
    citation_count: Optional[int] = None
    is_open_access: bool = False
    romanian_translation_available: bool = False

class ResearchResponse(BaseModel):
    query: str
    results: List[ResearchResult]
    summary: str = Field(description="AI-generated summary of research findings")
    total_sources: int
    research_quality_score: float = Field(
        ge=0.0, 
        le=1.0,
        description="Overall quality score based on source credibility"
    )
    romanian_sources_count: int = Field(
        default=0,
        description="Number of Romanian sources included"
    )
    timestamp: datetime
    search_suggestions: List[str] = Field(
        default_factory=list,
        description="Suggested related searches"
    )

# Romanian healthcare specific models
class EmergencyContact(BaseModel):
    name: str
    phone: str
    description: str
    available_24_7: bool = False

class MedicalInstitution(BaseModel):
    name: str
    website: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    city: str = "Bucharest"
    specialties: List[str] = Field(default_factory=list)
    emergency_services: bool = False
    accepts_cnas: bool = True
    languages_supported: List[LanguageCode] = Field(
        default_factory=lambda: [LanguageCode.ROMANIAN]
    )

class RomanianHealthcareInfo(BaseModel):
    emergency_contacts: List[EmergencyContact]
    major_hospitals: List[MedicalInstitution]
    health_ministry: Dict[str, str]
    cnas_info: Dict[str, str]
    useful_links: Dict[str, str]
    patient_rights: List[str] = Field(default_factory=list)

# User feedback and analytics
class UserFeedback(BaseModel):
    response_id: str = Field(description="ID of the response being rated")
    rating: int = Field(
        ge=1, 
        le=5,
        description="User rating from 1 (poor) to 5 (excellent)"
    )
    feedback_text: Optional[str] = Field(
        None,
        max_length=1000,
        description="Optional text feedback"
    )
    improvement_suggestions: Optional[str] = Field(
        None,
        max_length=1000,
        description="Suggestions for improvement"
    )
    was_helpful: bool = Field(description="Whether the response was helpful")
    accuracy_rating: Optional[int] = Field(
        None,
        ge=1,
        le=5,
        description="Rating of medical accuracy (if applicable)"
    )
    timestamp: datetime = Field(default_factory=datetime.now)
    user_type: str = Field(
        default="patient",
        description="Type of user: patient, healthcare_worker, student"
    )

# System monitoring models
class SystemMetrics(BaseModel):
    cpu_usage: float
    memory_usage: float
    active_connections: int
    requests_per_minute: int
    average_response_time: float
    error_rate: float
    grok_api_status: str
    tavily_api_status: str
    timestamp: datetime

class APIUsageStats(BaseModel):
    total_requests: int
    successful_requests: int
    failed_requests: int
    average_response_time: float
    most_common_queries: List[str]
    language_distribution: Dict[LanguageCode, int]
    analysis_type_distribution: Dict[AnalysisType, int]
    timestamp: datetime

# Validation helpers
class MedicalDataValidator:
    """Utility class for medical data validation"""
    
    @staticmethod
    def validate_vital_signs(data: Dict[str, Any]) -> Dict[str, str]:
        """Validate vital signs data"""
        issues = {}
        
        if 'blood_pressure_systolic' in data:
            systolic = data['blood_pressure_systolic']
            if not 70 <= systolic <= 250:
                issues['blood_pressure_systolic'] = 'Value outside normal range (70-250)'
        
        if 'heart_rate' in data:
            hr = data['heart_rate']
            if not 30 <= hr <= 200:
                issues['heart_rate'] = 'Value outside normal range (30-200)'
        
        if 'temperature' in data:
            temp = data['temperature']
            if not 35.0 <= temp <= 42.0:
                issues['temperature'] = 'Value outside normal range (35.0-42.0°C)'
        
        return issues
    
    @staticmethod
    def validate_lab_values(data: Dict[str, Any]) -> Dict[str, str]:
        """Validate common lab values"""
        issues = {}
        
        # Add lab value validations as needed
        if 'glucose' in data:
            glucose = data['glucose']
            if glucose < 0 or glucose > 600:
                issues['glucose'] = 'Glucose value outside possible range'
        
        return issues
