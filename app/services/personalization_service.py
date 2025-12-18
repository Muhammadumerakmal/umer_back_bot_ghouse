"""Personalization service."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional, Dict, Tuple
from app.models.personalization import PersonalizedContent
from app.models.user import User
from app.core.gemini_client import personalize_content


async def get_personalized_content(
    db: AsyncSession,
    user_id: int,
    chapter_id: str,
    original_content: str
) -> Tuple[str, bool]:
    """
    Get personalized content for a user and chapter.
    
    Returns:
        Tuple of (personalized_content, is_cached)
    """
    # Check if we have cached personalized content
    result = await db.execute(
        select(PersonalizedContent).where(
            PersonalizedContent.user_id == user_id,
            PersonalizedContent.chapter_id == chapter_id
        )
    )
    cached = result.scalar_one_or_none()
    
    if cached:
        return cached.personalized_content, True
    
    # Get user background
    user_result = await db.execute(select(User).where(User.id == user_id))
    user = user_result.scalar_one_or_none()
    
    if not user:
        return original_content, False
    
    # Create user background dict
    user_background = {
        "software_background": user.software_background or "",
        "hardware_background": user.hardware_background or "",
        "experience_level": user.experience_level or "beginner"
    }
    
    # Generate personalized content
    personalized = await personalize_content(original_content, user_background)
    
    # Cache it
    new_cache = PersonalizedContent(
        user_id=user_id,
        chapter_id=chapter_id,
        original_content=original_content,
        personalized_content=personalized
    )
    
    db.add(new_cache)
    await db.commit()
    
    return personalized, False
