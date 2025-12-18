"""User model."""

from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from app.core.database import Base


class User(Base):
    """User model for authentication and personalization."""
    
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255))
    
    # Background questionnaire fields
    software_background = Column(Text)  # e.g., "Python, JavaScript, React"
    hardware_background = Column(Text)  # e.g., "Arduino, Raspberry Pi, Robotics"
    experience_level = Column(String(50))  # beginner, intermediate, advanced
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
