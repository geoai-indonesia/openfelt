"""Async database engine + session factory.

SQLAlchemy 2.0 async with the asyncpg driver in production; aiosqlite for the
local default and tests. The Feature store (PostGIS geometry, GeoAlchemy2)
arrives in Sprint 3 — Sprint 1 tables are dialect-portable on purpose so the
suite can run on sqlite without Postgres.
"""

from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from .config import settings

engine = create_async_engine(settings.database_url, future=True, pool_pre_ping=True)

SessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def get_session() -> AsyncIterator[AsyncSession]:
    """FastAPI dependency yielding a request-scoped session."""
    async with SessionLocal() as session:
        yield session


# Convenience alias for route signatures.
DbSession = Annotated[AsyncSession, Depends(get_session)]
