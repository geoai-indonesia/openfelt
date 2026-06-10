"""Vector tile server — dynamic MVT from PostGIS (OF-S4-1, ADR-003).

`GET /api/tiles/{dataset}/{z}/{x}/{y}.mvt` reprojects 4326→3857, clips to the
tile envelope, and uses the GIST index via `&&`. v1 tiles carry geometry + id
only (small + fast); full attributes come from the feature-query API.
"""

import uuid

from fastapi import APIRouter, Response
from sqlalchemy import text

from ..db import DbSession
from ..security.deps import CurrentUser
from ..services.authz import get_dataset_for_read

router = APIRouter(prefix="/api/tiles", tags=["tiles"])

_MVT_SQL = text(
    """
    WITH bounds AS (SELECT ST_TileEnvelope(:z, :x, :y) AS env)
    SELECT ST_AsMVT(t, 'features', 4096, 'geom') AS tile
    FROM (
        SELECT
            ST_AsMVTGeom(ST_Transform(f.geometry, 3857), bounds.env, 4096, 64, true) AS geom,
            f.id::text AS id
        FROM features f, bounds
        WHERE f.dataset_id = :dataset_id
          AND f.geometry && ST_Transform(bounds.env, 4326)
    ) AS t
    WHERE t.geom IS NOT NULL
    """
)


@router.get("/{dataset_id}/{z}/{x}/{y}.mvt")
async def get_tile(
    dataset_id: uuid.UUID, z: int, x: int, y: int, user: CurrentUser, db: DbSession
) -> Response:
    await get_dataset_for_read(db, user, dataset_id)
    result = await db.execute(
        _MVT_SQL, {"z": z, "x": x, "y": y, "dataset_id": str(dataset_id)}
    )
    tile = result.scalar_one_or_none()
    if not tile:
        return Response(status_code=204)  # empty tile
    return Response(
        content=bytes(tile),
        media_type="application/vnd.mapbox-vector-tile",
        headers={"Cache-Control": "public, max-age=300"},
    )
