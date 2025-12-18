"""Google Gemini client wrapper."""

import asyncio
from functools import partial
from app.config import settings

try:
    import google.generativeai as genai
    # Initialize Gemini client
    genai.configure(api_key=settings.GEMINI_API_KEY)
    model = genai.GenerativeModel('gemini-flash-latest')
except Exception as e:
    print(f"Warning: Could not initialize Gemini client: {e}")
    model = None


def _generate_sync(prompt: str, context: str = "") -> str:
    """Synchronous generation helper."""
    if not model:
        return "Error: Gemini client not initialized. Please check your GEMINI_API_KEY."
    
    if context:
        full_prompt = f"""You are a helpful assistant for the Physical AI & Humanoid Robotics textbook.

Context from the book:
{context}

User question: {prompt}

Instructions:
1. If the context contains the answer, use it.
2. If the context says "Qdrant is not connected" or is irrelevant, ANSWER FROM YOUR OWN GENERAL KNOWLEDGE about Physical AI and Robotics.
3. Be helpful and educational."""
    else:
        full_prompt = f"""You are a helpful assistant for the Physical AI & Humanoid Robotics textbook.

User question: {prompt}

Please provide a helpful, educational answer about Physical AI and Robotics."""
    
    response = model.generate_content(full_prompt)
    return response.text


async def generate_response(prompt: str, context: str = "") -> str:
    """Generate a response using Google Gemini."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, partial(_generate_sync, prompt, context))


def _translate_sync(text: str) -> str:
    """Synchronous translation helper."""
    if not model:
        return "Error: Gemini client not initialized. Please check your GEMINI_API_KEY."
    
    prompt = f"""Translate the following technical content to Urdu. Maintain technical terms where appropriate and ensure the translation is clear and accurate.

Content to translate:
{text}"""
    
    response = model.generate_content(prompt)
    return response.text


async def translate_to_urdu(text: str) -> str:
    """Translate text to Urdu using Google Gemini."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, partial(_translate_sync, text))


def _personalize_sync(content: str, user_background: dict) -> str:
    """Synchronous personalization helper."""
    if not model:
        return "Error: Gemini client not initialized. Please check your GEMINI_API_KEY."
    
    software_bg = user_background.get("software_background", "")
    hardware_bg = user_background.get("hardware_background", "")
    experience = user_background.get("experience_level", "beginner")
    
    prompt = f"""You are an expert educator who adapts technical content to match the reader's background and experience level.

Adapt the following content for a reader with this background:
- Software experience: {software_bg}
- Hardware experience: {hardware_bg}
- Experience level: {experience}

Make the content more relatable by:
1. Using examples from technologies they know
2. Adjusting complexity to their level
3. Adding practical applications relevant to their background

Original content:
{content}

Provide the personalized version:"""
    
    response = model.generate_content(prompt)
    return response.text


async def personalize_content(content: str, user_background: dict) -> str:
    """Personalize content based on user's background using Google Gemini."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, partial(_personalize_sync, content, user_background))
