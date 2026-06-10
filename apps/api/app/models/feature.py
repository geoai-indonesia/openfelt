"""Feature — the bulk geometry store (PRD §6, CLAUDE.md §4.1).

This is the ONE spatial table: geometry in PostGIS (EPSG:4326), attributes in
JSONB, GIST + GIN indexed. It is referenced by `Layer.dataset_id` only and is
NEVER placed in the CRDT. Because it needs PostGIS, the sqlite test harness
excludes this table from `create_all` (see tests/conftest.py).
"""

import uuid

from geoalchemy2 import Geometry
from sqlalchemy import ForeignKey, Index
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base, uuid_pk


class Feature(Base):
    __tablename__ = "features"

    id: Mapped[uuid.UUID] = uuid_pk()
    dataset_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("datasets.id", ondelete="CASCADE"), index=True, nullable=False
    )
    # Canonical CRS is EPSG:4326 (PRD §4.5); display reprojects to 3857.
    geometry: Mapped[object] = mapped_column(
        Geometry(geometry_type="GEOMETRY", srid=4326, spatial_index=False), nullable=False
    )
    properties: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    __table_args__ = (
        Index("idx_features_geometry", "geometry", postgresql_using="gist"),
        Index("idx_features_properties", "properties", postgresql_using="gin"),
    )
