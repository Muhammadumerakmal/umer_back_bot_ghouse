"""List available Gemini models."""
import sys
sys.path.insert(0, '.')

from app.config import settings
import google.generativeai as genai

print(f"Listing models with API Key: {settings.OPENAI_API_KEY[:20]}...")

try:
    genai.configure(api_key=settings.OPENAI_API_KEY)
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"- {m.name}")
except Exception as e:
    print(f"❌ Error: {e}")
