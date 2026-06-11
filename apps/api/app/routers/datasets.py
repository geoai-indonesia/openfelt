"""Dataset ingest (OF-S3-1) + feature query (OF-S3-3/S4 precursor).

Upload validates (format/size), stores the raw file to object storage, creates a
`Dataset` in `processing`, and enqueues the GDAL worker. The client polls status,
then fetches features as GeoJSON. (Large layers move to MVT tiling in Sprint 4.)
"""

import json
import uuid
from typing import Annotated

from fastapi import APIRouter, File, UploadFile
from fastapi.concurrency import run_in_threadpool
from sqlalchemy import text

from ..core.errors import bad_request
from ..db import DbSession
from ..jobs import enqueue_ingest
from ..models.dataset import Dataset, DatasetSource, DatasetStatus
from ..schemas.common import AUTH_RESPONSES
from ..schemas.datasets import DatasetOut, FeatureCollection
from ..security.deps import CsrfChecked, CurrentUser
from ..security.ingest import IngestValidationError, validate_upload
from ..services.authz import get_dataset_for_read, get_map_for_write
from ..storage import put_bytes

router = APIRouter(prefix="/api", tags=["datasets"], responses=AUTH_RESPONSES)


@router.post("/maps/{map_id}/datasets", response_model=DatasetOut, status_code=201)
async def upload_dataset(
    map_id: uuid.UUID,
    user: CurrentUser,
    _csrf: CsrfChecked,
    db: DbSession,
    file: Annotated[UploadFile, File()],
) -> DatasetOut:
    m = await get_map_for_write(db, user, map_id)
    contents = await file.read()
    filename = file.filename or "upload"
    try:
        ext = validate_upload(filename, len(contents))
    except IngestValidationError as exc:
        raise bad_request(str(exc)) from exc

    key = f"datasets/{uuid.uuid4()}/{filename}"
    storage_uri = await run_in_threadpool(put_bytes, key, contents, file.content_type)

    dataset = Dataset(
        org_id=m.org_id,
        name=filename,
        source_type=DatasetSource.upload,
        original_format=ext,
        storage_uri=storage_uri,
        status=DatasetStatus.processing,
    )
    db.add(dataset)
    await db.commit()
    await db.refresh(dataset)

    enqueue_ingest(dataset.id, m.id)
    return DatasetOut.model_validate(dataset)


@router.get("/datasets/{dataset_id}", response_model=DatasetOut)
async def get_dataset(dataset_id: uuid.UUID, user: CurrentUser, db: DbSession) -> DatasetOut:
    dataset = await get_dataset_for_read(db, user, dataset_id)
    return DatasetOut.model_validate(dataset)


def _as_dict(value: object) -> dict:
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        return json.loads(value)
    return {}


@router.get("/datasets/{dataset_id}/features", response_model=FeatureCollection)
async def get_features(
    dataset_id: uuid.UUID,
    user: CurrentUser,
    db: DbSession,
    limit: int = 50000,
    bbox: str | None = None,
    cursor: str | None = None,
) -> FeatureCollection:
    """GeoJSON features with bbox filtering and stable keyset paging (OF-S4-4).
    `bbox=minx,miny,maxx,maxy` (EPSG:4326); `cursor` = last id from a prior page."""
    await get_dataset_for_read(db, user, dataset_id)
    limit = max(1, min(limit, 200_000))

    where = ["dataset_id = :id"]
    params: dict[str, object] = {"id": str(dataset_id), "n": limit}

    if bbox:
        try:
            minx, miny, maxx, maxy = (float(v) for v in bbox.split(","))
        except ValueError as exc:
            raise bad_request("bbox must be 'minx,miny,maxx,maxy'") from exc
        where.append("geometry && ST_MakeEnvelope(:minx, :miny, :maxx, :maxy, 4326)")
        params |= {"minx": minx, "miny": miny, "maxx": maxx, "maxy": maxy}

    if cursor:
        where.append("id > :cursor")
        params["cursor"] = cursor

    sql = (
        "SELECT id, ST_AsGeoJSON(geometry) AS geom, properties FROM features "
        f"WHERE {' AND '.join(where)} ORDER BY id LIMIT :n"
    )
    rows = list(await db.execute(text(sql), params))
    features = [
        {
            "type": "Feature",
            "id": str(fid),
            "geometry": json.loads(geom) if geom else None,
            "properties": _as_dict(props),
        }
        for fid, geom, props in rows
    ]
    next_cursor = str(rows[-1][0]) if len(rows) == limit else None
    return FeatureCollection(features=features, next_cursor=next_cursor)
