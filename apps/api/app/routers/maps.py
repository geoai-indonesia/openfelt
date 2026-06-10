"""Map CRUD + autosave (OF-S1-3) and the dashboard list (OF-S2-3 stub).

Every route is authenticated; writes additionally require a valid CSRF token.
Row-level authorization is enforced via services.authz on every map access.
"""

import uuid

from fastapi import APIRouter, Response, status
from sqlalchemy import select

from ..core.errors import bad_request
from ..db import DbSession
from ..models.map import Map, SharingPolicy
from ..models.user import Membership
from ..schemas.common import AUTH_RESPONSES
from ..schemas.maps import MapCreateIn, MapOut, MapSummary, MapUpdateIn
from ..security.deps import CsrfChecked, CurrentUser
from ..services.authz import get_map_for_read, get_map_for_write
from ..services.bootstrap import primary_org_id

router = APIRouter(prefix="/api/maps", tags=["maps"], responses=AUTH_RESPONSES)


@router.post("", response_model=MapOut, status_code=201)
async def create_map(
    payload: MapCreateIn, user: CurrentUser, _csrf: CsrfChecked, db: DbSession
) -> MapOut:
    org_id = await primary_org_id(db, user)
    m = Map(org_id=org_id, owner_id=user.id)
    if payload.title is not None:
        m.title = payload.title
    if payload.description is not None:
        m.description = payload.description
    if payload.viewport is not None:
        m.viewport_json = payload.viewport.model_dump()
    if payload.basemap_id is not None:
        m.basemap_id = payload.basemap_id
    if payload.basemap_labels is not None:
        m.basemap_labels = payload.basemap_labels
    if payload.custom_basemap is not None:
        m.custom_basemap_json = payload.custom_basemap.model_dump()
    if payload.logo_url is not None:
        m.logo_url = payload.logo_url
    if payload.sharing_policy is not None:
        m.sharing_policy = payload.sharing_policy
    db.add(m)
    await db.commit()
    await db.refresh(m)
    return MapOut.from_model(m)


@router.post("/{map_id}/duplicate", response_model=MapOut, status_code=201)
async def duplicate_map(
    map_id: uuid.UUID, user: CurrentUser, _csrf: CsrfChecked, db: DbSession
) -> MapOut:
    """Independent copy in the same org, owned by the current user (PRD §5.1).
    Layers/drawings are deep-copied here once they exist (S3+); datasets are
    referenced, never copied."""
    src = await get_map_for_read(db, user, map_id)
    copy = Map(
        org_id=src.org_id,
        owner_id=user.id,
        title=f"Copy of {src.title}"[:300],
        description=src.description,
        viewport_json=dict(src.viewport_json),
        basemap_id=src.basemap_id,
        basemap_labels=src.basemap_labels,
        custom_basemap_json=dict(src.custom_basemap_json) if src.custom_basemap_json else None,
        logo_url=src.logo_url,
        sharing_policy=SharingPolicy.private,
    )
    db.add(copy)
    await db.commit()
    await db.refresh(copy)
    return MapOut.from_model(copy)


@router.get("", response_model=list[MapSummary])
async def list_maps(user: CurrentUser, db: DbSession, q: str | None = None) -> list[MapSummary]:
    stmt = (
        select(Map)
        .join(Membership, Membership.org_id == Map.org_id)
        .where(Membership.user_id == user.id)
    )
    if q:
        stmt = stmt.where(Map.title.ilike(f"%{q}%"))
    stmt = stmt.order_by(Map.updated_at.desc())
    result = await db.execute(stmt)
    return [MapSummary.model_validate(m) for m in result.scalars().all()]


@router.get("/{map_id}", response_model=MapOut)
async def get_map(map_id: uuid.UUID, user: CurrentUser, db: DbSession) -> MapOut:
    m = await get_map_for_read(db, user, map_id)
    return MapOut.from_model(m)


@router.patch("/{map_id}", response_model=MapOut)
async def update_map(
    map_id: uuid.UUID,
    payload: MapUpdateIn,
    user: CurrentUser,
    _csrf: CsrfChecked,
    db: DbSession,
) -> MapOut:
    m = await get_map_for_write(db, user, map_id)
    fields = payload.model_dump(exclude_unset=True)
    if not fields:
        raise bad_request("No fields to update")
    if "title" in fields and fields["title"] is not None:
        m.title = fields["title"]
    if "description" in fields:
        m.description = fields["description"]
    if "viewport" in fields and payload.viewport is not None:
        m.viewport_json = payload.viewport.model_dump()
    if "basemap_id" in fields and fields["basemap_id"] is not None:
        m.basemap_id = fields["basemap_id"]
    if "basemap_labels" in fields and fields["basemap_labels"] is not None:
        m.basemap_labels = fields["basemap_labels"]
    if "custom_basemap" in fields:
        m.custom_basemap_json = (
            payload.custom_basemap.model_dump() if payload.custom_basemap else None
        )
    if "logo_url" in fields:  # null clears the logo
        m.logo_url = fields["logo_url"]
    if "sharing_policy" in fields and fields["sharing_policy"] is not None:
        m.sharing_policy = fields["sharing_policy"]
    await db.commit()
    await db.refresh(m)
    return MapOut.from_model(m)


@router.delete("/{map_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_map(
    map_id: uuid.UUID, user: CurrentUser, _csrf: CsrfChecked, db: DbSession
) -> Response:
    m = await get_map_for_write(db, user, map_id)
    await db.delete(m)
    await db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
