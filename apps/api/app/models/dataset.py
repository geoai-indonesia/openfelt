"""Dataset & Layer (PRD §6).

A `Dataset` is ingested source data (its bulk geometry lives in `Feature`/PostGIS);
a `Layer` is a styled reference to a dataset placed on a map. Neither carries
geometry, so both are dialect-portable (the sqlite test suite can create them).
"""

import enum
import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import Boolean, Enum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import JSON

from .base import Base, created_at_column, uuid_pk


class DatasetSource(enum.StrEnum):
    upload = "upload"
    drawn = "drawn"
    service = "service"


class DatasetStatus(enum.StrEnum):
    processing = "processing"
    ready = "ready"
    error = "error"


class Dataset(Base):
    __tablename__ = "datasets"

    id: Mapped[uuid.UUID] = uuid_pk()
    org_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE"), index=True
    )
    name: Mapped[str] = mapped_column(String(300), nullable=False)
    source_type: Mapped[DatasetSource] = mapped_column(
        Enum(DatasetSource, native_enum=False, length=20), default=DatasetSource.upload
    )
    original_format: Mapped[str | None] = mapped_column(String(50), nullable=True)
    original_crs: Mapped[str | None] = mapped_column(String(50), nullable=True)
    storage_uri: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    feature_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    geometry_type: Mapped[str | None] = mapped_column(String(30), nullable=True)
    bbox: Mapped[list[float] | None] = mapped_column(JSON, nullable=True)  # [minx,miny,maxx,maxy]
    status: Mapped[DatasetStatus] = mapped_column(
        Enum(DatasetStatus, native_enum=False, length=20), default=DatasetStatus.processing
    )
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = created_at_column()


class Layer(Base):
    __tablename__ = "layers"

    id: Mapped[uuid.UUID] = uuid_pk()
    map_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("maps.id", ondelete="CASCADE"), index=True
    )
    dataset_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("datasets.id", ondelete="CASCADE"), nullable=True
    )
    name: Mapped[str] = mapped_column(String(300), nullable=False)
    geometry_type: Mapped[str | None] = mapped_column(String(30), nullable=True)
    style_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    filter_json: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    opacity: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    min_zoom: Mapped[int | None] = mapped_column(Integer, nullable=True)
    max_zoom: Mapped[int | None] = mapped_column(Integer, nullable=True)
    z_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    visible: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = created_at_column()
