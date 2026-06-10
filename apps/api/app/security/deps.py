"""FastAPI auth dependencies.

`get_current_session` runs once per request (FastAPI caches it), so depending on
both `get_current_user` and `verify_csrf` in a write route costs a single DB
lookup while enforcing authentication *and* CSRF.
"""

from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import settings
from ..core.errors import forbidden, unauthorized
from ..db import get_session
from ..models.user import Session, User
from .sessions import get_session_by_token


async def get_current_session(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_session)],
) -> Session:
    raw = request.cookies.get(settings.session_cookie_name)
    if not raw:
        raise unauthorized()
    session = await get_session_by_token(db, raw)
    if session is None or session.is_expired:
        raise unauthorized("Session expired or invalid")
    return session


async def get_current_user(
    session: Annotated[Session, Depends(get_current_session)],
) -> User:
    return session.user


async def verify_csrf(
    request: Request,
    session: Annotated[Session, Depends(get_current_session)],
) -> Session:
    header = request.headers.get(settings.csrf_header_name)
    if not header or header != session.csrf_token:
        raise forbidden("Missing or invalid CSRF token")
    return session


CurrentUser = Annotated[User, Depends(get_current_user)]
CsrfChecked = Annotated[Session, Depends(verify_csrf)]
