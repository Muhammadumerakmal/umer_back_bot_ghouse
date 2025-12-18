from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from app.config import settings
import os

_engine = None
_session_maker = None

def get_async_engine():
    global _engine
    if _engine is None:
        database_url = settings.DATABASE_URL
        if os.environ.get("TESTING"):
            database_url = "sqlite+aiosqlite:///./test.db"
        elif database_url and database_url.startswith("postgresql://"):
            database_url = database_url.replace("postgresql://", "postgresql+asyncpg://")

        _engine = create_async_engine(
            database_url,
            echo=settings.ENV == "development",
            future=True
        )
    return _engine

def get_async_session_maker():
    global _session_maker
    if _session_maker is None:
        _session_maker = async_sessionmaker(
            bind=get_async_engine(),
            class_=AsyncSession,
            expire_on_commit=False
        )
    return _session_maker

Base = declarative_base()

async def get_db():
    """Dependency for getting async database session."""
    session_maker = get_async_session_maker()
    async with session_maker() as session:
        try:
            yield session
        finally:
            await session.close()
