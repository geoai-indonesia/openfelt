"""Map request/response schemas (PRD §5.1, §7)."""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from ..models.map import SharingPolicy


class Viewport(BaseModel):
    """Map camera state persisted for restore-on-reload (PRD §5.1 acceptance)."""

    center: list[float] = Field(min_length=2, max_length=2)
    zoom: float = Field(ge=0, le=24)
    bearing: float = Field(default=0, ge=-360, le=360)
    pitch: float = Field(default=0, ge=0, le=85)


class CustomBasemap(BaseModel):
    """An XYZ/MVT tile source the user supplied (PRD §5.3 custom basemap)."""

    url: str = Field(max_length=2000)
    attribution: str = Field(default="", max_length=500)


# A 256 KB image is ~350 KB as a base64 data URI; cap with headroom.
LOGO_MAX_LEN = 500_000


class MapCreateIn(BaseModel):
    title: str | None = Field(default=None, max_length=300)
    description: str | None = None
    viewport: Viewport | None = None
    basemap_id: str | None = Field(default=None, max_length=100)
    basemap_labels: bool | None = None
    custom_basemap: CustomBasemap | None = None
    logo_url: str | None = Field(default=None, max_length=LOGO_MAX_LEN)
    sharing_policy: SharingPolicy | None = None


class MapUpdateIn(BaseModel):
    """All fields optional — autosave PATCHes only what changed."""

    title: str | None = Field(default=None, max_length=300)
    description: str | None = None
    viewport: Viewport | None = None
    basemap_id: str | None = Field(default=None, max_length=100)
    basemap_labels: bool | None = None
    custom_basemap: CustomBasemap | None = None
    logo_url: str | None = Field(default=None, max_length=LOGO_MAX_LEN)
    sharing_policy: SharingPolicy | None = None


class MapOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    org_id: uuid.UUID
    owner_id: uuid.UUID
    title: str
    description: str | None
    viewport: Viewport
    basemap_id: str
    basemap_labels: bool
    custom_basemap: CustomBasemap | None
    logo_url: str | None
    sharing_policy: SharingPolicy
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_model(cls, m: object) -> "MapOut":
        custom = m.custom_basemap_json  # type: ignore[attr-defined]
        return cls(
            id=m.id,  # type: ignore[attr-defined]
            org_id=m.org_id,  # type: ignore[attr-defined]
            owner_id=m.owner_id,  # type: ignore[attr-defined]
            title=m.title,  # type: ignore[attr-defined]
            description=m.description,  # type: ignore[attr-defined]
            viewport=Viewport(**m.viewport_json),  # type: ignore[attr-defined]
            basemap_id=m.basemap_id,  # type: ignore[attr-defined]
            basemap_labels=m.basemap_labels,  # type: ignore[attr-defined]
            custom_basemap=CustomBasemap(**custom) if custom else None,
            logo_url=m.logo_url,  # type: ignore[attr-defined]
            sharing_policy=m.sharing_policy,  # type: ignore[attr-defined]
            created_at=m.created_at,  # type: ignore[attr-defined]
            updated_at=m.updated_at,  # type: ignore[attr-defined]
        )


class MapSummary(BaseModel):
    """Lightweight dashboard row (thumbnails arrive in S2)."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    basemap_id: str
    sharing_policy: SharingPolicy
    owner_id: uuid.UUID
    updated_at: datetime
