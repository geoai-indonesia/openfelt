"""Dataset & Layer response schemas (PRD §5.2, §5.3)."""

import uuid
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from ..models.dataset import DatasetStatus


class DatasetOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    status: DatasetStatus
    original_format: str | None
    original_crs: str | None
    feature_count: int | None
    geometry_type: str | None
    bbox: list[float] | None
    error_message: str | None


class LayerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    map_id: uuid.UUID
    dataset_id: uuid.UUID | None
    name: str
    geometry_type: str | None
    style: dict[str, Any]
    opacity: float
    min_zoom: int | None
    max_zoom: int | None
    z_index: int
    visible: bool
    feature_count: int | None
    # The dataset extent [minx,miny,maxx,maxy] (EPSG:4326) for "zoom to layer".
    bbox: list[float] | None
    # True when the layer should render as MVT tiles instead of GeoJSON (ADR-003).
    tiled: bool

    @classmethod
    def from_model(
        cls,
        layer: object,
        feature_count: int | None = None,
        tiled: bool = False,
        bbox: list[float] | None = None,
    ) -> "LayerOut":
        return cls(
            id=layer.id,  # type: ignore[attr-defined]
            map_id=layer.map_id,  # type: ignore[attr-defined]
            dataset_id=layer.dataset_id,  # type: ignore[attr-defined]
            name=layer.name,  # type: ignore[attr-defined]
            geometry_type=layer.geometry_type,  # type: ignore[attr-defined]
            style=layer.style_json or {},  # type: ignore[attr-defined]
            opacity=layer.opacity,  # type: ignore[attr-defined]
            min_zoom=layer.min_zoom,  # type: ignore[attr-defined]
            max_zoom=layer.max_zoom,  # type: ignore[attr-defined]
            z_index=layer.z_index,  # type: ignore[attr-defined]
            visible=layer.visible,  # type: ignore[attr-defined]
            feature_count=feature_count,
            bbox=bbox,
            tiled=tiled,
        )


class LayerUpdateIn(BaseModel):
    """Partial layer update (OF-S4-2). All optional — autosave patches a subset."""

    name: str | None = Field(default=None, max_length=300)
    visible: bool | None = None
    opacity: float | None = Field(default=None, ge=0, le=1)
    min_zoom: int | None = Field(default=None, ge=0, le=24)
    max_zoom: int | None = Field(default=None, ge=0, le=24)
    style: dict[str, Any] | None = None


class LayerOrderIn(BaseModel):
    """New top-to-bottom (or array) order of layer ids; index becomes z_index."""

    order: list[uuid.UUID]


class FeatureCollection(BaseModel):
    type: str = "FeatureCollection"
    features: list[dict[str, Any]]
    next_cursor: str | None = None
