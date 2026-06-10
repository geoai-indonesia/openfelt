"""Integration-test harness for the PostGIS geo paths (MVT tiles, feature
GeoJSON, tiling threshold) — the code the sqlite unit suite can't reach.

Postgres source, in order of preference:
  1. TEST_DATABASE_URL (e.g. a CI PostGIS service), else
  2. an ephemeral PostgreSQL+PostGIS spun up from local binaries (PG_BIN),
     as the current user — no Docker, no sudo.
If neither is available, the integration tests skip.
"""

import asyncio
import os
import pathlib
import shutil
import socket
import subprocess
import tempfile

import asyncpg
import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.db import get_session
from app.main import app
from app.models import Base

PG_BIN = os.getenv("PG_BIN", "/usr/lib/postgresql/18/bin")

# Tables to wipe between tests (CASCADE handles FK order).
_TRUNCATE = text(
    "TRUNCATE features, layers, datasets, maps, memberships, oauth_accounts, "
    "sessions, users, organizations CASCADE"
)


def _free_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


async def _provision(port: int) -> None:
    """Wait for the server, then create the app DB + PostGIS extension (asyncpg —
    no psql subprocess, no shell sleep)."""
    deadline = asyncio.get_event_loop().time() + 30
    conn = None
    while True:
        try:
            conn = await asyncpg.connect(
                host="127.0.0.1", port=port, user="postgres", database="postgres"
            )
            break
        except (OSError, asyncpg.PostgresError):
            if asyncio.get_event_loop().time() > deadline:
                raise
            await asyncio.sleep(0.3)
    try:
        await conn.execute("CREATE DATABASE ofapp")
    finally:
        await conn.close()
    c2 = await asyncpg.connect(host="127.0.0.1", port=port, user="postgres", database="ofapp")
    try:
        await c2.execute("CREATE EXTENSION IF NOT EXISTS postgis")
    finally:
        await c2.close()


@pytest.fixture(scope="session")
def pg_url():
    """An async SQLAlchemy URL to a PostGIS database for the test session."""
    env_url = os.getenv("TEST_DATABASE_URL")
    if env_url:
        yield env_url
        return

    initdb = pathlib.Path(PG_BIN, "initdb")
    postgres = pathlib.Path(PG_BIN, "postgres")
    if not postgres.exists():
        pytest.skip(f"TEST_DATABASE_URL unset and no Postgres binaries at {PG_BIN}")

    datadir = tempfile.mkdtemp(prefix="of-pgdata-")
    sockdir = tempfile.mkdtemp(prefix="of-pgsock-")
    port = _free_port()

    try:
        subprocess.run(
            [str(initdb), "-D", datadir, "-U", "postgres", "--auth=trust", "-E", "UTF8"],
            check=True,
            capture_output=True,
        )
    except (subprocess.CalledProcessError, OSError) as exc:
        shutil.rmtree(datadir, ignore_errors=True)
        shutil.rmtree(sockdir, ignore_errors=True)
        pytest.skip(f"initdb failed: {exc}")

    # Launch the server in the foreground as a child process we own.
    proc = subprocess.Popen(
        [
            str(postgres),
            "-D",
            datadir,
            "-p",
            str(port),
            "-k",
            sockdir,
            "-c",
            "listen_addresses=127.0.0.1",
            "-c",
            "fsync=off",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        asyncio.run(_provision(port))
        yield f"postgresql+asyncpg://postgres@127.0.0.1:{port}/ofapp"
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
        shutil.rmtree(datadir, ignore_errors=True)
        shutil.rmtree(sockdir, ignore_errors=True)


@pytest_asyncio.fixture
async def pg(pg_url):
    """(AsyncClient, sessionmaker) wired to PostGIS; data truncated after each test."""
    engine = create_async_engine(pg_url)
    async with engine.begin() as conn:
        # Idempotent: ephemeral DB already has it; a CI service DB may not.
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis"))
        await conn.run_sync(Base.metadata.create_all)
    sessionmaker = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

    async def _override():
        async with sessionmaker() as session:
            yield session

    app.dependency_overrides[get_session] = _override
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client, sessionmaker

    app.dependency_overrides.clear()
    async with sessionmaker() as session:
        await session.execute(_TRUNCATE)
        await session.commit()
    await engine.dispose()
