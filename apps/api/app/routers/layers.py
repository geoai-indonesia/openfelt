"""Map layers (OF-S3-3 / OF-S4-2). Layers are created by the ingest worker;
the client lists, reorders, restyles, and manages them. Full stack management:
visibility, opacity, rename, zoom range, draw order (z_index). State persists
here; it becomes CRDT-backed in Sprint 8."""

import uuid

from fastapi import APIRouter, Response, status
from sqlalchemy import select

from ..config import settings
from ..core.errors import not_found
from ..db import DbSession
from ..models.dataset import Dataset, Layer
from ..schemas.common import AUTH_RESPONSES
from ..schemas.datasets import LayerOrderIn, LayerOut, LayerUpdateIn
from ..security.deps import CsrfChecked, CurrentUser
from ..services.authz import get_map_for_read, get_map_for_write

router = APIRouter(prefix="/api/maps", tags=["layers"], responses=AUTH_RESPONSES)


async def _layers_out(db, map_id: uuid.UUID) -> list[LayerOut]:
    result = await db.execute(
        select(Layer, Dataset.feature_count, Dataset.bbox)
        .outerjoin(Dataset, Dataset.id == Layer.dataset_id)
        .where(Layer.map_id == map_id)
        .order_by(Layer.z_index)
    )
    threshold = settings.tiling_threshold
    return [
        LayerOut.from_model(layer, fc, (fc or 0) > threshold, bbox)
        for layer, fc, bbox in result.all()
    ]


@router.get("/{map_id}/layers", response_model=list[LayerOut])
async def list_layers(map_id: uuid.UUID, user: CurrentUser, db: DbSession) -> list[LayerOut]:
    await get_map_for_read(db, user, map_id)
    return await _layers_out(db, map_id)


@router.patch("/{map_id}/layers/{layer_id}", response_model=LayerOut)
async def update_layer(
    map_id: uuid.UUID,
    layer_id: uuid.UUID,
    payload: LayerUpdateIn,
    user: CurrentUser,
    _csrf: CsrfChecked,
    db: DbSession,
) -> LayerOut:
    await get_map_for_write(db, user, map_id)
    layer = await db.get(Layer, layer_id)
    if layer is None or layer.map_id != map_id:
        raise not_found("Layer not found")

    fields = payload.model_dump(exclude_unset=True)
    if fields.get("name"):
        layer.name = fields["name"]
    if "visible" in fields and fields["visible"] is not None:
        layer.visible = fields["visible"]
    if "opacity" in fields and fields["opacity"] is not None:
        layer.opacity = fields["opacity"]
    if "min_zoom" in fields:
        layer.min_zoom = fields["min_zoom"]
    if "max_zoom" in fields:
        layer.max_zoom = fields["max_zoom"]
    if fields.get("style") is not None:
        layer.style_json = fields["style"]
    await db.commit()

    fc = None
    bbox = None
    if layer.dataset_id is not None:
        row = (
            await db.execute(
                select(Dataset.feature_count, Dataset.bbox).where(Dataset.id == layer.dataset_id)
            )
        ).first()
        if row is not None:
            fc, bbox = row
    return LayerOut.from_model(layer, fc, (fc or 0) > settings.tiling_threshold, bbox)


@router.put("/{map_id}/layers/order", response_model=list[LayerOut])
async def reorder_layers(
    map_id: uuid.UUID,
    payload: LayerOrderIn,
    user: CurrentUser,
    _csrf: CsrfChecked,
    db: DbSession,
) -> list[LayerOut]:
    await get_map_for_write(db, user, map_id)
    for index, layer_id in enumerate(payload.order):
        layer = await db.get(Layer, layer_id)
        if layer is not None and layer.map_id == map_id:
            layer.z_index = index
    await db.commit()
    return await _layers_out(db, map_id)


@router.delete("/{map_id}/layers/{layer_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_layer(
    map_id: uuid.UUID, layer_id: uuid.UUID, user: CurrentUser, _csrf: CsrfChecked, db: DbSession
) -> Response:
    await get_map_for_write(db, user, map_id)
    layer = await db.get(Layer, layer_id)
    if layer is None or layer.map_id != map_id:
        raise not_found("Layer not found")
    await db.delete(layer)
    await db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
