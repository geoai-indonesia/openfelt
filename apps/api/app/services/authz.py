"""Row-level authorization for maps (PRD §8; CLAUDE.md §4.6 — authz on every
map route). Sprint 1 scope: a user may act on a map only through membership in
the map's organization. Link/public sharing (read without membership) and the
Commenter/Viewer role matrix arrive in Sprint 8.
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.errors import not_found
from ..models.dataset import Dataset
from ..models.map import Map
from ..models.user import Membership, OrgRole, User


async def _membership(db: AsyncSession, user: User, org_id: object) -> Membership | None:
    result = await db.execute(
        select(Membership).where(
            Membership.user_id == user.id, Membership.org_id == org_id
        )
    )
    return result.scalar_one_or_none()


async def get_map_for_read(db: AsyncSession, user: User, map_id: object) -> Map:
    """Return the map if the user may read it, else 404 (don't leak existence)."""
    m = await db.get(Map, map_id)
    if m is None or await _membership(db, user, m.org_id) is None:
        raise not_found("Map not found")
    return m


async def get_map_for_write(db: AsyncSession, user: User, map_id: object) -> Map:
    """Return the map if the user may modify/delete it, else 404.

    Editor+ is required to write. For S1 that means owner/admin in the org, or
    being the map's creator.
    """
    m = await db.get(Map, map_id)
    if m is None:
        raise not_found("Map not found")
    membership = await _membership(db, user, m.org_id)
    if membership is None:
        raise not_found("Map not found")
    can_write = m.owner_id == user.id or membership.role in (OrgRole.owner, OrgRole.admin)
    if not can_write:
        raise not_found("Map not found")
    return m


async def get_dataset_for_read(db: AsyncSession, user: User, dataset_id: object) -> Dataset:
    """Return the dataset if the user belongs to its org, else 404."""
    ds = await db.get(Dataset, dataset_id)
    if ds is None or await _membership(db, user, ds.org_id) is None:
        raise not_found("Dataset not found")
    return ds
