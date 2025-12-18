"""Chat schemas."""

from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class ChatQuery(BaseModel):
    """Schema for chat query request."""
    query: str
    selected_text: Optional[str] = None  # For text selection queries


class ChatResponse(BaseModel):
    """Schema for chat response."""
    response: str
    context_chunks: Optional[List[dict]] = None


class ChatHistoryItem(BaseModel):
    """Schema for a single chat history item."""
    id: int
    query: str
    response: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class ChatHistoryResponse(BaseModel):
    """Schema for chat history list."""
    history: List[ChatHistoryItem]
