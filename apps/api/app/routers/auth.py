"""Authentication routes (OF-S1-2): email+password and one OAuth provider.

Sessions are httpOnly cookies; the client echoes the returned CSRF token on
writes. On first sign-in a personal organization is created (bootstrap).
"""

from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response
from fastapi.responses import RedirectResponse

from ..config import settings
from ..core.errors import conflict, not_found, unauthorized
from ..db import DbSession
from ..models.user import Session, User
from ..schemas.auth import AuthOut, LoginIn, RegisterIn, UserOut
from ..security.deps import get_current_session, get_current_user, verify_csrf
from ..security.oauth import ENABLED_PROVIDERS, oauth, provider_enabled
from ..security.passwords import hash_password, verify_password
from ..security.sessions import (
    clear_session_cookie,
    create_session,
    revoke_session,
    set_session_cookie,
)
from ..services.bootstrap import create_user_with_org, get_user_by_email, upsert_oauth_user

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=AuthOut, status_code=201)
async def register(payload: RegisterIn, response: Response, db: DbSession) -> AuthOut:
    if await get_user_by_email(db, payload.email):
        raise conflict("An account with this email already exists")
    user = await create_user_with_org(
        db,
        email=payload.email,
        name=payload.name,
        password_hash=hash_password(payload.password),
    )
    raw, session = await create_session(db, user)
    await db.commit()
    set_session_cookie(response, raw)
    return AuthOut(user=UserOut.model_validate(user), csrf_token=session.csrf_token)


@router.post("/login", response_model=AuthOut)
async def login(payload: LoginIn, response: Response, db: DbSession) -> AuthOut:
    user = await get_user_by_email(db, payload.email)
    if user is None or user.password_hash is None or not verify_password(
        user.password_hash, payload.password
    ):
        raise unauthorized("Invalid email or password")
    raw, session = await create_session(db, user)
    await db.commit()
    set_session_cookie(response, raw)
    return AuthOut(user=UserOut.model_validate(user), csrf_token=session.csrf_token)


@router.post("/logout")
async def logout(
    response: Response,
    db: DbSession,
    session: Annotated[Session, Depends(verify_csrf)],
) -> dict[str, str]:
    await revoke_session(db, session)
    await db.commit()
    clear_session_cookie(response)
    return {"status": "signed_out"}


@router.get("/me", response_model=UserOut)
async def me(user: Annotated[User, Depends(get_current_user)]) -> UserOut:
    return UserOut.model_validate(user)


@router.get("/csrf")
async def csrf(session: Annotated[Session, Depends(get_current_session)]) -> dict[str, str]:
    """Re-fetch the CSRF token for an existing session (e.g. after reload)."""
    return {"csrf_token": session.csrf_token}


@router.get("/providers")
async def providers() -> dict[str, list[str]]:
    return {"providers": sorted(ENABLED_PROVIDERS)}


@router.get("/oauth/{provider}/login")
async def oauth_login(provider: str, request: Request) -> Response:
    if not provider_enabled(provider):
        raise not_found("OAuth provider not configured")
    client = oauth.create_client(provider)
    redirect_uri = request.url_for("oauth_callback", provider=provider)
    return await client.authorize_redirect(request, str(redirect_uri))


@router.get("/oauth/{provider}/callback", name="oauth_callback")
async def oauth_callback(
    provider: str, request: Request, response: Response, db: DbSession
) -> RedirectResponse:
    if not provider_enabled(provider):
        raise not_found("OAuth provider not configured")
    client = oauth.create_client(provider)
    token = await client.authorize_access_token(request)
    profile = (await client.get("user", token=token)).json()

    account_id = str(profile["id"])
    email = profile.get("email") or f"{profile['login']}@users.noreply.github.com"
    name = profile.get("name") or profile.get("login") or email
    user = await upsert_oauth_user(
        db,
        provider=provider,
        account_id=account_id,
        email=email,
        name=name,
        avatar_url=profile.get("avatar_url"),
    )
    raw, _ = await create_session(db, user)
    await db.commit()

    redirect = RedirectResponse(url=f"{settings.web_origin}/dashboard")
    set_session_cookie(redirect, raw)
    return redirect
