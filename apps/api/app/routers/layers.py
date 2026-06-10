"""Map layers (OF-S3-3 / OF-S4-2 precursor). Layers are created by the ingest
worker on success; the client lists them to render. Full stack management
(reorder, opacity, solo, grouping) arrives in Sprint 4."""

import uuid

from fastapi import APIRouter, Response, status
from sqlalchemy import select

from ..config import settings
from ..core.errors import not_found
from ..db import DbSession
from ..models.dataset import Dataset, Layer
from ..schemas.common import AUTH_RESPONSES
from ..schemas.datasets import LayerOut
from ..security.deps import CsrfChecked, CurrentUser
from ..services.authz import get_map_for_read, get_map_for_write

router = APIRouter(prefix="/api/maps", tags=["layers"], responses=AUTH_RESPONSES)


@router.get("/{map_id}/layers", response_model=list[LayerOut])
async def list_layers(map_id: uuid.UUID, user: CurrentUser, db: DbSession) -> list[LayerOut]:
    await get_map_for_read(db, user, map_id)
    result = await db.execute(
        select(Layer, Dataset.feature_count)
        .outerjoin(Dataset, Dataset.id == Layer.dataset_id)
        .where(Layer.map_id == map_id)
        .order_by(Layer.z_index)
    )
    threshold = settings.tiling_threshold
    return [
        LayerOut.from_model(layer, fc, (fc or 0) > threshold)
        for layer, fc in result.all()
    ]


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
