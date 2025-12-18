"""Chat history model."""

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class ChatHistory(Base):
    """Chat history model for storing conversations."""
    
    __tablename__ = "chat_history"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    query = Column(Text, nullable=False)
    response = Column(Text, nullable=False)
    context_chunks = Column(JSON)  # Store retrieved chunks as JSON
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
