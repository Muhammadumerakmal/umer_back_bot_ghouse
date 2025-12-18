from app.config import settings
import sys

try:
    print(f"DATABASE_URL: {settings.DATABASE_URL}")
except Exception as e:
    print(f"Error accessing settings: {e}")
