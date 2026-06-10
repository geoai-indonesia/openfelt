"""Server-side sessions backed by the `sessions` table.

The cookie carries an opaque random token; only its SHA-256 is stored, so a DB
read cannot reveal a usable session secret. A per-session CSRF token is issued
for the double-submit defence (see security/deps.verify_csrf).
"""

import hashlib
import secrets
from datetime import timedelta

from fastapi import Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ..config import settings
from ..models.base import utcnow
from ..models.user import Session, User


def _hash_token(raw: str) -> str:
    return hashlib.sha256(raw.encode()).hexdigest()


async def create_session(db: AsyncSession, user: User) -> tuple[str, Session]:
    """Create a session row; return the raw cookie token (shown once) + row."""
    raw = secrets.token_urlsafe(32)
    session = Session(
        token_hash=_hash_token(raw),
        csrf_token=secrets.token_urlsafe(24),
        user_id=user.id,
        expires_at=utcnow() + timedelta(seconds=settings.session_ttl_seconds),
    )
    db.add(session)
    await db.flush()
    return raw, session


async def get_session_by_token(db: AsyncSession, raw: str) -> Session | None:
    result = await db.execute(
        select(Session)
        .options(selectinload(Session.user))  # eager-load: async lazy access would fail
        .where(Session.token_hash == _hash_token(raw))
    )
    return result.scalar_one_or_none()


async def revoke_session(db: AsyncSession, session: Session) -> None:
    await db.delete(session)


def set_session_cookie(response: Response, raw: str) -> None:
    response.set_cookie(
        key=settings.session_cookie_name,
        value=raw,
        max_age=settings.session_ttl_seconds,
        httponly=True,
        samesite="lax",
        secure=settings.cookie_secure,
        path="/",
    )


def clear_session_cookie(response: Response) -> None:
    response.delete_cookie(settings.session_cookie_name, path="/")
