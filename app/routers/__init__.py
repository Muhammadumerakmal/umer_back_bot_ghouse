"""Routers package."""

from app.routers.auth import router as auth_router
from app.routers.chat import router as chat_router
from app.routers.personalization import router as personalization_router

__all__ = ["auth_router", "chat_router", "personalization_router"]
