"""Authentication schemas."""

from pydantic import BaseModel, EmailStr
from typing import Optional


class UserSignup(BaseModel):
    """Schema for user signup."""
    email: EmailStr
    password: str
    full_name: Optional[str] = None
    software_background: Optional[str] = None
    hardware_background: Optional[str] = None
    experience_level: Optional[str] = "beginner"


class UserSignin(BaseModel):
    """Schema for user signin."""
    email: EmailStr
    password: str


class Token(BaseModel):
    """Schema for JWT token response."""
    access_token: str
    token_type: str = "bearer"


class UserProfile(BaseModel):
    """Schema for user profile response."""
    id: int
    email: str
    full_name: Optional[str]
    software_background: Optional[str]
    hardware_background: Optional[str]
    experience_level: Optional[str]
    
    class Config:
        from_attributes = True
