"""The Map — OpenFelt's core document (PRD §5.1, §6).

Sprint 1 persists title/description/viewport/basemap/sharing. From Sprint 8 the
editorial document state becomes CRDT-backed; the row here remains the
authoritative snapshot + ownership/authz anchor.
"""

import enum
import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import JSON

from .base import Base, created_at_column, utcnow, uuid_pk

# A blank map opens on a whole-world view until data arrives.
DEFAULT_VIEWPORT: dict[str, Any] = {"center": [0.0, 20.0], "zoom": 1.5, "bearing": 0, "pitch": 0}


class SharingPolicy(enum.StrEnum):
    private = "private"
    org = "org"
    link = "link"
    public = "public"


class Map(Base):
    __tablename__ = "maps"

    id: Mapped[uuid.UUID] = uuid_pk()
    org_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE"), index=True
    )
    owner_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))

    title: Mapped[str] = mapped_column(String(300), default="Untitled map", nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Per-project logo shown in the editor toolbar. Small images stored inline as
    # a data URI; large/CDN logos would move to object storage in a later sprint.
    logo_url: Mapped[str | None] = mapped_column(Text, nullable=True)

    viewport_json: Mapped[dict[str, Any]] = mapped_column(
        JSON, default=lambda: dict(DEFAULT_VIEWPORT), nullable=False
    )
    basemap_id: Mapped[str] = mapped_column(String(100), default="light", nullable=False)
    basemap_labels: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    # When basemap_id == "custom": {"url": "...{z}/{x}/{y}...", "attribution": "..."}
    custom_basemap_json: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    sharing_policy: Mapped[SharingPolicy] = mapped_column(
        Enum(SharingPolicy, native_enum=False, length=20),
        default=SharingPolicy.private,
        nullable=False,
    )

    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )
