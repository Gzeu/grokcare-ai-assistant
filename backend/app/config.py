import os
from pydantic_settings import BaseSettings
from pydantic import Field
from openai import OpenAI
from functools import lru_cache

class Settings(BaseSettings):
    xai_api_key: str = Field(..., description="xAI Grok API key")
    xai_base_url: str = Field(default="https://api.x.ai/v1", description="xAI API base URL")
    grok_model: str = Field(default="grok-beta", description="Grok model name")
    tavily_api_key: str = Field(..., description="Tavily AI API key")
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8000)
    cors_origins: str = Field(default="http://localhost:3000")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(default=2048, ge=100, le=8192)
    max_file_size: int = Field(default=10 * 1024 * 1024)
    secret_key: str = Field(default="your-secret-key-change-in-production")
    algorithm: str = Field(default="HS256")
    access_token_expire_minutes: int = Field(default=30)

    class Config:
        env_file = ".env"
        case_sensitive = False

    @property
    def cors_origins_list(self):
        return [origin.strip() for origin in self.cors_origins.split(",")]

settings = Settings()

@lru_cache()
def load_grok_client():
    """Initialize Grok client for medical AI assistant"""
    return OpenAI(
        api_key=settings.xai_api_key,
        base_url=settings.xai_base_url
    )

@lru_cache()
def load_grok_vision_client():
    """Initialize Grok client optimized for vision tasks"""
    return OpenAI(
        api_key=settings.xai_api_key,
        base_url=settings.xai_base_url
    )
