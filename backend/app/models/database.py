"""Database models for GroqCare AI (Future implementation)

This module will contain SQLAlchemy models for:
- User management
- Consultation history
- Analytics and metrics
- Feedback storage

Currently using in-memory storage, database implementation planned for v2.0
"""

from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, Float, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from datetime import datetime

Base = declarative_base()

class User(Base):
    """User model for future authentication system"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True)
    hashed_password = Column(String(255))
    full_name = Column(String(255))
    is_active = Column(Boolean, default=True)
    is_healthcare_professional = Column(Boolean, default=False)
    preferred_language = Column(String(2), default="en")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
class Consultation(Base):
    """Consultation history model"""
    __tablename__ = "consultations"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True)  # Anonymous consultations allowed
    conversation_id = Column(String(255), index=True)
    query_text = Column(Text)
    response_text = Column(Text)
    language = Column(String(2))
    analysis_type = Column(String(50))
    urgency_level = Column(String(20))
    confidence_score = Column(Float)
    feedback_rating = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
class ResearchQuery(Base):
    """Research query history"""
    __tablename__ = "research_queries"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True)
    query = Column(String(500))
    results_count = Column(Integer)
    quality_score = Column(Float)
    language = Column(String(2))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
class SystemMetric(Base):
    """System metrics for monitoring"""
    __tablename__ = "system_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    metric_name = Column(String(100))
    metric_value = Column(Float)
    additional_data = Column(JSON, nullable=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
class UserFeedbackDB(Base):
    """User feedback storage"""
    __tablename__ = "user_feedback"
    
    id = Column(Integer, primary_key=True, index=True)
    response_id = Column(String(255), index=True)
    rating = Column(Integer)
    feedback_text = Column(Text, nullable=True)
    improvement_suggestions = Column(Text, nullable=True)
    was_helpful = Column(Boolean)
    accuracy_rating = Column(Integer, nullable=True)
    user_type = Column(String(50))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

# Database utility functions (for future use)
class DatabaseManager:
    """Database management utilities"""
    
    @staticmethod
    def create_tables(engine):
        """Create all database tables"""
        Base.metadata.create_all(bind=engine)
    
    @staticmethod
    def get_consultation_stats(session, days: int = 30):
        """Get consultation statistics for the last N days"""
        from datetime import timedelta
        cutoff_date = datetime.now() - timedelta(days=days)
        
        stats = session.query(Consultation).filter(
            Consultation.created_at >= cutoff_date
        ).all()
        
        return {
            "total_consultations": len(stats),
            "average_rating": sum(s.feedback_rating for s in stats if s.feedback_rating) / len([s for s in stats if s.feedback_rating]) if stats else 0,
            "language_breakdown": {"en": 0, "ro": 0},  # Calculate actual breakdown
            "urgency_levels": {}  # Calculate actual breakdown
        }

# Note: Actual database implementation will be added in future versions
# Currently, the application works without persistent storage
