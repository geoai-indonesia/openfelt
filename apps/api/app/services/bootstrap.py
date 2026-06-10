"""Account bootstrap: on first sign-in a User gets a personal Organization and
an owner Membership (PRD §6; OF-S1-2 acceptance)."""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.user import Membership, OAuthAccount, Organization, OrgRole, User


async def get_user_by_email(db: AsyncSession, email: str) -> User | None:
    result = await db.execute(select(User).where(User.email == email.lower()))
    return result.scalar_one_or_none()


async def create_user_with_org(
    db: AsyncSession,
    *,
    email: str,
    name: str,
    password_hash: str | None = None,
    avatar_url: str | None = None,
) -> User:
    user = User(
        email=email.lower(),
        name=name,
        password_hash=password_hash,
        avatar_url=avatar_url,
    )
    org = Organization(name=f"{name}'s workspace")
    db.add_all([user, org])
    await db.flush()  # assign ids

    db.add(Membership(user_id=user.id, org_id=org.id, role=OrgRole.owner))
    await db.flush()
    return user


async def upsert_oauth_user(
    db: AsyncSession,
    *,
    provider: str,
    account_id: str,
    email: str,
    name: str,
    avatar_url: str | None = None,
) -> User:
    """Find-or-create a user for an OAuth identity, linking the external account."""
    existing = await db.execute(
        select(OAuthAccount).where(
            OAuthAccount.provider == provider,
            OAuthAccount.provider_account_id == account_id,
        )
    )
    account = existing.scalar_one_or_none()
    if account is not None:
        user = await db.get(User, account.user_id)
        assert user is not None
        return user

    user = await get_user_by_email(db, email)
    if user is None:
        user = await create_user_with_org(db, email=email, name=name, avatar_url=avatar_url)
    db.add(
        OAuthAccount(user_id=user.id, provider=provider, provider_account_id=account_id)
    )
    await db.flush()
    return user


async def primary_org_id(db: AsyncSession, user: User) -> uuid.UUID:
    """The org a new map is created in — for S1 this is the user's personal org."""
    result = await db.execute(
        select(Membership.org_id)
        .where(Membership.user_id == user.id)
        .order_by(Membership.role)  # 'admin','member','owner' — fine for single-org S1
    )
    org_id = result.scalars().first()
    if org_id is None:  # defensive: every user should have one
        raise RuntimeError("user has no organization membership")
    return org_id
