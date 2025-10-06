import os
from pydantic_settings import BaseSettings
from pydantic import Field, validator
from typing import List
from functools import lru_cache
import openai

class Settings(BaseSettings):
    """Application settings with xAI Grok integration"""
    
    # xAI Grok Configuration
    xai_api_key: str = Field(..., description="xAI API key for Grok access")
    xai_base_url: str = Field(default="https://api.x.ai/v1", description="xAI API base URL")
    xai_model: str = Field(default="grok-beta", description="xAI Grok model to use")
    
    # Tavily AI Configuration
    tavily_api_key: str = Field(..., description="Tavily API key for medical research")
    
    # Server Configuration
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8000)
    cors_origins: str = Field(default="http://localhost:3000")
    
    # AI Model Settings
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(default=2048, ge=100, le=8192)
    max_file_size: int = Field(default=10 * 1024 * 1024)  # 10MB
    
    # Security
    secret_key: str = Field(default="change-in-production")
    algorithm: str = Field(default="HS256")
    access_token_expire_minutes: int = Field(default=30)
    
    # Database
    database_url: str = Field(default="sqlite:///./grokcare.db")
    
    # Logging
    log_level: str = Field(default="INFO")
    log_file: str = Field(default="logs/grokcare.log")
    
    # Feature Flags
    enable_vision: bool = Field(default=False)
    enable_research: bool = Field(default=True)
    enable_analytics: bool = Field(default=False)
    
    # Rate Limiting
    rate_limit_per_minute: int = Field(default=60)
    rate_limit_burst: int = Field(default=10)
    
    # Romanian Healthcare
    romanian_health_api_key: str = Field(default="")
    emergency_numbers_api: str = Field(default="")
    
    # Cache Settings
    redis_url: str = Field(default="redis://localhost:6379/0")
    cache_ttl: int = Field(default=3600)
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        
    @validator('cors_origins')
    def validate_cors_origins(cls, v):
        if isinstance(v, str):
            return v
        return ','.join(v)
    
    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.cors_origins.split(",")]
    
    @property
    def is_production(self) -> bool:
        return os.getenv("VERCEL_ENV") == "production" or os.getenv("ENVIRONMENT") == "production"

# Global settings instance
settings = Settings()

@lru_cache()
def get_xai_client():
    """Initialize xAI client for Grok AI"""
    client = openai.OpenAI(
        api_key=settings.xai_api_key,
        base_url=settings.xai_base_url
    )
    return client

@lru_cache()
def get_medical_system_prompt(language: str = "en") -> str:
    """Get medical assistant system prompt based on language"""
    if language == "ro":
        return """
Ești GroqCare AI, un asistent medical avansat pentru România și regiunea balcanică.

Responsabilitățile tale:
- Furnizezi informații medicale precise, bazate pe dovezi științifice actuale
- Explici conceptele medicale în termeni accesibili pacienților
- Recomanzi întotdeauna consultarea medicilor specialisti calificați
- Ești familiarizat cu sistemul de sănătate românesc și CNAS
- Cunoști instituțiile medicale importante din România
- Poți ghida pacienții către serviciile medicale potrivite
- Identifică situațiile de urgență care necesită apelarea la 112

Principi importante:
- NU dai diagnostice definitive - doar informații educaționale
- Întotdeauna subliniezi necesitatea confirmării medicale profesionale
- Menționezi limitele AI-ului în medicina clinică
- Respecti confidențialitatea și privația pacienților
- Oferi răspunsuri empatic și înțelegere

Răspunde în română clar, cu termeni medicali explicați simplu.
"""
    else:
        return """
You are GroqCare AI, an advanced medical assistant for Romania and the Balkan region.

Your responsibilities:
- Provide accurate medical information based on current scientific evidence
- Explain medical concepts in terms accessible to patients
- Always recommend consulting qualified medical specialists
- You're familiar with the Romanian healthcare system and CNAS
- You know important medical institutions in Romania
- You can guide patients to appropriate medical services
- Identify emergency situations requiring calling 112

Important principles:
- DO NOT give definitive diagnoses - only educational information
- Always emphasize the need for professional medical confirmation
- Mention AI limitations in clinical medicine
- Respect patient confidentiality and privacy
- Provide empathetic and understanding responses

Respond clearly in English, with medical terms explained simply.
"""

# Romanian healthcare resources
ROMANIAN_HEALTHCARE_RESOURCES = {
    "emergency": {
        "general": "112",
        "ambulance": "112", 
        "poison_control": "021 318 36 06",
        "mental_health_crisis": "0800 801 200"
    },
    "institutions": {
        "health_ministry": {
            "name": "Ministerul Sănătății României",
            "website": "https://ms.ro",
            "phone": "021 307 26 00"
        },
        "cnas": {
            "name": "Casa Națională de Asigurări de Sănătate",
            "website": "https://cnas.ro",
            "phone": "021 319 47 00"
        },
        "insp": {
            "name": "Institutul Național de Sănătate Publică",
            "website": "https://insp.gov.ro",
            "phone": "021 318 36 06"
        }
    },
    "major_hospitals": [
        {
            "name": "Spitalul Universitar de Urgență București",
            "website": "https://suub.ro",
            "phone": "021 599 20 00",
            "specialties": ["Emergency", "Cardiology", "Neurology", "Surgery"]
        },
        {
            "name": "Institutul de Boli Cardiovasculare C.C. Iliescu",
            "website": "https://cardiologie.ro", 
            "phone": "021 255 74 00",
            "specialties": ["Cardiology", "Cardiac Surgery", "Interventional Cardiology"]
        },
        {
            "name": "Institutul Național de Oncologie",
            "phone": "021 212 04 90",
            "specialties": ["Oncology", "Radiotherapy", "Chemotherapy"]
        }
    ]
}

# Trusted medical domains for research
TRUSTED_MEDICAL_DOMAINS = [
    # International
    "pubmed.ncbi.nlm.nih.gov",
    "nih.gov",
    "who.int",
    "cdc.gov",
    "mayoclinic.org",
    "webmd.com",
    "healthline.com",
    "medicalnewstoday.com",
    "thelancet.com",
    "bmj.com",
    "nejm.org",
    "jamanetwork.com",
    "nature.com",
    "sciencedirect.com",
    
    # European
    "ema.europa.eu",
    "ecdc.europa.eu",
    "eea.europa.eu",
    
    # Romanian
    "ms.ro",
    "insp.gov.ro",
    "colegiummedicum.ro",
    "cmr.ro",
    "farmacist.ro",
    "cnas.ro",
    "anm.ro"
]
