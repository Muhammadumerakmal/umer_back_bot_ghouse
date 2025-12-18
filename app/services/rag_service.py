"""RAG (Retrieval Augmented Generation) service."""

from typing import List, Dict, Optional, Tuple
from app.services.qdrant_service import search_similar_chunks
from app.core.gemini_client import generate_response
import logging

logger = logging.getLogger(__name__)


async def rag_query(query: str, selected_text: Optional[str] = None) -> Tuple[str, List[Dict]]:
    """
    Perform RAG query.
    
    Args:
        query: User's question
        selected_text: Optional text selected by user for context-specific questions
    
    Returns:
        Tuple of (response, context_chunks)
    """
    try:
        if selected_text:
            # If user selected text, use it as primary context
            context = f"Selected text:\n{selected_text}\n\n"
            
            # Also search for related chunks
            chunks = await search_similar_chunks(query, limit=3)
            if chunks:
                context += "Related content from the book:\n"
                for chunk in chunks:
                    context += f"\n{chunk['text']}\n"
        else:
            # Search for relevant chunks
            chunks = await search_similar_chunks(query, limit=5)
            
            if not chunks:
                logger.warning("No chunks found for query")
                return "I couldn't find relevant information in the book to answer your question.", []
            
            # Build context from chunks
            context = "Relevant content from the book:\n\n"
            for chunk in chunks:
                context += f"{chunk['text']}\n\n"
        
        # Generate response using Gemini
        try:
            response = await generate_response(query, context)
            return response, chunks if not selected_text else []
        except Exception as gemini_error:
            logger.error(f"Gemini API error: {gemini_error}")
            # Return helpful fallback message
            return (
                f"I found relevant content about your question: {chunks[0]['text'][:200]}... "
                f"However, I'm having trouble generating a detailed response right now. "
                f"Please try again in a moment!",
                chunks
            )
            
    except Exception as e:
        logger.error(f"RAG query error: {e}")
        return f"Sorry, I encountered an error: {str(e)}. Please try again!", []



def format_context_from_chunks(chunks: List[Dict]) -> str:
    """Format context string from chunk list."""
    context = ""
    for chunk in chunks:
        context += f"{chunk['text']}\n\n"
    return context
