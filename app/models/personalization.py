"""Personalized content cache model."""

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.sql import func
from app.core.database import Base


class PersonalizedContent(Base):
    """Cache for personalized content per user per chapter."""
    
    __tablename__ = "personalized_content"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    chapter_id = Column(String(100), nullable=False)  # e.g., "chapter-01-intro-physical-ai"
    
    original_content = Column(Text, nullable=False)
    personalized_content = Column(Text, nullable=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        UniqueConstraint('user_id', 'chapter_id', name='uix_user_chapter'),
    )
