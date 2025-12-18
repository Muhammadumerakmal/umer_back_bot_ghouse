"""Personalization schemas."""

from pydantic import BaseModel


class PersonalizeRequest(BaseModel):
    """Schema for personalization request."""
    chapter_id: str
    content: str


class PersonalizeResponse(BaseModel):
    """Schema for personalization response."""
    personalized_content: str
    cached: bool = False


class TranslateRequest(BaseModel):
    """Schema for translation request."""
    chapter_id: str
    content: str


class TranslateResponse(BaseModel):
    """Schema for translation response."""
    translated_content: str
