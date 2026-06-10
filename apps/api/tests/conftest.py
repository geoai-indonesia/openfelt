"""Test harness: each test gets a fresh in-memory sqlite DB wired into the app
via a dependency override, exercised through httpx's ASGI transport. No
Postgres required — the Sprint 1 schema is dialect-portable on purpose.
"""

import os

os.environ.setdefault("ENVIRONMENT", "test")
os.environ.setdefault("SESSION_SECRET", "test-secret")

import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from app.db import get_session
from app.main import app
from app.models import Base


@pytest_asyncio.fixture
async def client() -> AsyncClient:
    engine = create_async_engine(
        "sqlite+aiosqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,  # one shared connection => in-memory DB persists
    )
    # The `features` table is PostGIS-only (GeoAlchemy2 geometry); skip it on
    # sqlite. Feature ingest is covered by Postgres integration tests.
    nonspatial = [t for t in Base.metadata.sorted_tables if t.name != "features"]
    async with engine.begin() as conn:
        await conn.run_sync(lambda c: Base.metadata.create_all(c, tables=nonspatial))

    test_sessionmaker = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

    async def _override_get_session():
        async with test_sessionmaker() as session:
            yield session

    app.dependency_overrides[get_session] = _override_get_session

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c

    app.dependency_overrides.clear()
    await engine.dispose()
