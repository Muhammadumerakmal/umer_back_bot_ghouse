"""Personalization and translation router."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.gemini_client import translate_to_urdu
from app.schemas.personalization import (
    PersonalizeRequest, 
    PersonalizeResponse,
    TranslateRequest,
    TranslateResponse
)
from app.services.personalization_service import get_personalized_content
from app.models.user import User
from app.dependencies import get_current_user

router = APIRouter(prefix="/api", tags=["personalization"])


@router.post("/personalize/chapter", response_model=PersonalizeResponse)
async def personalize_chapter(
    request: PersonalizeRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Personalize chapter content based on user's background.
    
    - **chapter_id**: ID of the chapter (e.g., "chapter-01-intro-physical-ai")
    - **content**: Original chapter content
    
    Returns personalized content adapted to the user's software/hardware background
    and experience level.
    """
    try:
        personalized, is_cached = await get_personalized_content(
            db=db,
            user_id=current_user.id,
            chapter_id=request.chapter_id,
            original_content=request.content
        )
        
        return PersonalizeResponse(
            personalized_content=personalized,
            cached=is_cached
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error personalizing content: {str(e)}")


@router.post("/translate/chapter", response_model=TranslateResponse)
async def translate_chapter(
    request: TranslateRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Translate chapter content to Urdu.
    
    - **chapter_id**: ID of the chapter
    - **content**: Original chapter content in English
    
    Returns the content translated to Urdu.
    """
    try:
        translated = await translate_to_urdu(request.content)
        
        return TranslateResponse(
            translated_content=translated
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error translating content: {str(e)}")
