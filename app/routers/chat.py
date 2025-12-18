"""Chat router for RAG queries."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional
import logging
from app.core.database import get_db
from app.schemas.chat import ChatQuery, ChatResponse, ChatHistoryResponse
from app.services.rag_service import rag_query
from app.models.chat import ChatHistory
from app.models.user import User
from app.dependencies import get_current_user_optional

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("/query", response_model=ChatResponse)
async def chat_query(
    query_data: ChatQuery,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    """
    Query the RAG chatbot.
    
    - **query**: The user's question
    - **selected_text**: Optional text selected from the book for context-specific questions
    
    This endpoint works for both:
    1. General questions about the book (selected_text is None)
    2. Questions about specific selected text (selected_text provided)
    """
    try:
        # Perform RAG query
        response, context_chunks = await rag_query(
            query=query_data.query,
            selected_text=query_data.selected_text
        )
        
        # Save to chat history if user is authenticated
        if current_user:
            try:
                chat_entry = ChatHistory(
                    user_id=current_user.id,
                    query=query_data.query,
                    response=response,
                    context_chunks=[chunk for chunk in context_chunks]
                )
                db.add(chat_entry)
                await db.commit()
            except Exception as db_error:
                # Log but don't fail the request if history save fails
                logger.warning(f"Failed to save chat history: {db_error}")
        
        return ChatResponse(
            response=response,
            context_chunks=context_chunks
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Chat query error: {e}", exc_info=True)
        # Return a user-friendly error with the actual response we got
        # This prevents generic "could not process" messages
        raise HTTPException(
            status_code=500,
            detail="Sorry, I encountered a technical issue. Please try again!"
        )



@router.get("/history", response_model=ChatHistoryResponse)
async def get_chat_history(
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user_optional)
):
    """Get chat history for the current user."""
    if not current_user:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    result = await db.execute(
        select(ChatHistory)
        .where(ChatHistory.user_id == current_user.id)
        .order_by(ChatHistory.created_at.desc())
        .limit(limit)
    )
    
    history = result.scalars().all()
    
    return ChatHistoryResponse(history=history)
