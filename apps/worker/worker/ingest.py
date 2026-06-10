"""Vector ingest (OF-S3-2): parse → reproject to EPSG:4326 → PostGIS Feature
store → auto-style → create the map layer.

Runs in the worker (untrusted input is parsed here, away from the API). GDAL/GEOS
/PROJ ship in the geopandas/pyogrio/shapely/pyproj wheels — no system libs.
"""

import json
import os
import tempfile
import uuid

import geopandas as gpd
import pandas as pd
from shapely import force_2d
from shapely import wkt as shapely_wkt
from sqlalchemy import create_engine, text

from . import config, storage
from .celery_app import celery_app

LAT_NAMES = {"lat", "latitude", "y", "lat_dd"}
LNG_NAMES = {"lon", "lng", "long", "longitude", "x", "lon_dd"}
WKT_NAMES = {"geometry", "wkt", "the_geom", "geom", "wkt_geom"}

FEATURE_BATCH = 1000


class IngestError(Exception):
    """A user-readable ingest failure (surfaced on the dataset)."""


def _read_csv(path: str) -> gpd.GeoDataFrame:
    df = pd.read_csv(path)
    by_lower = {c.lower(): c for c in df.columns}
    wkt_col = next((by_lower[c] for c in by_lower if c in WKT_NAMES), None)
    if wkt_col:
        geom = df[wkt_col].apply(
            lambda v: shapely_wkt.loads(v) if isinstance(v, str) and v.strip() else None
        )
        return gpd.GeoDataFrame(df.drop(columns=[wkt_col]), geometry=geom, crs="EPSG:4326")
    lat_col = next((by_lower[c] for c in by_lower if c in LAT_NAMES), None)
    lng_col = next((by_lower[c] for c in by_lower if c in LNG_NAMES), None)
    if lat_col and lng_col:
        geom = gpd.points_from_xy(df[lng_col], df[lat_col])
        return gpd.GeoDataFrame(df, geometry=geom, crs="EPSG:4326")
    raise IngestError("CSV has no recognizable lat/lng or WKT columns")


def read_vector(raw: bytes, filename: str) -> gpd.GeoDataFrame:
    ext = os.path.splitext(filename.lower())[1]
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, f"input{ext}")
        with open(path, "wb") as fh:
            fh.write(raw)
        if ext == ".csv":
            return _read_csv(path)
        try:
            return gpd.read_file(path)
        except Exception as exc:  # noqa: BLE001 — convert to a user-readable error
            raise IngestError(f"Could not read {ext or 'file'}: {exc}") from exc


def to_wgs84(gdf: gpd.GeoDataFrame) -> tuple[gpd.GeoDataFrame, str | None]:
    original = str(gdf.crs) if gdf.crs is not None else None
    if gdf.crs is None:
        gdf = gdf.set_crs("EPSG:4326", allow_override=True)
    elif str(gdf.crs).upper() != "EPSG:4326":
        gdf = gdf.to_crs("EPSG:4326")
    return gdf, original


def geometry_type_of(gdf: gpd.GeoDataFrame) -> str:
    types = gdf.geometry.geom_type.dropna().unique().tolist()
    if not types:
        return "Unknown"
    return types[0] if len(types) == 1 else "Geometry"


def default_style(geometry_type: str) -> dict:
    """Geometry-appropriate default style (OF-S3-3 auto-style v0). Colourblind-safe
    blue; the client compiles this IR to MapLibre paint."""
    color = "#2f64e6"
    gt = (geometry_type or "").lower()
    if "point" in gt:
        return {
            "type": "circle",
            "color": color,
            "radius": 5,
            "opacity": 0.9,
            "strokeColor": "#ffffff",
            "strokeWidth": 1,
        }
    if "line" in gt:
        return {"type": "line", "color": color, "width": 2, "opacity": 0.95}
    return {"type": "fill", "color": color, "opacity": 0.35, "strokeColor": color, "strokeWidth": 1}


def _clean_props(record: dict) -> dict:
    out: dict = {}
    for key, value in record.items():
        if value is None or (not isinstance(value, (list, dict)) and pd.isna(value)):
            out[key] = None
        elif hasattr(value, "item"):  # numpy scalar
            out[key] = value.item()
        else:
            out[key] = value
    return out


def insert_features(engine, dataset_id: str, gdf: gpd.GeoDataFrame) -> int:
    geom_name = gdf.geometry.name
    attr_cols = [c for c in gdf.columns if c != geom_name]
    rows = []
    for geom, record in zip(gdf.geometry.values, gdf[attr_cols].to_dict("records")):
        if geom is None or geom.is_empty:
            continue
        # Drop any Z/M dimension — OpenFelt renders in 2D and the PostGIS column
        # is 2D (PointZ/3D inputs would otherwise be rejected).
        rows.append(
            {
                "id": str(uuid.uuid4()),
                "dataset_id": dataset_id,
                "wkb": force_2d(geom).wkb_hex,
                "props": json.dumps(_clean_props(record), default=str),
            }
        )
    if not rows:
        raise IngestError("No valid geometries found in the file")

    stmt = text(
        "INSERT INTO features (id, dataset_id, geometry, properties) VALUES "
        "(:id, :dataset_id, ST_SetSRID(ST_GeomFromWKB(decode(:wkb, 'hex')), 4326), "
        "CAST(:props AS jsonb))"
    )
    with engine.begin() as conn:
        for i in range(0, len(rows), FEATURE_BATCH):
            conn.execute(stmt, rows[i : i + FEATURE_BATCH])
    return len(rows)


@celery_app.task(name="ingest.dataset", bind=True)
def ingest_dataset(self, dataset_id: str, map_id: str) -> dict:  # noqa: ANN001
    engine = create_engine(config.SYNC_DATABASE_URL, future=True)
    try:
        with engine.connect() as conn:
            row = conn.execute(
                text("SELECT storage_uri, name FROM datasets WHERE id = :id"),
                {"id": dataset_id},
            ).first()
        if row is None:
            raise IngestError("Dataset not found")
        storage_uri, name = row

        raw = storage.get_bytes_from_uri(storage_uri)
        gdf, original_crs = to_wgs84(read_vector(raw, name))
        geom_type = geometry_type_of(gdf)
        count = insert_features(engine, dataset_id, gdf)
        bbox = [float(v) for v in gdf.total_bounds]
        style = default_style(geom_type)

        with engine.begin() as conn:
            conn.execute(
                text(
                    "UPDATE datasets SET status='ready', feature_count=:c, geometry_type=:g, "
                    "original_crs=:crs, bbox=CAST(:bbox AS json) WHERE id=:id"
                ),
                {
                    "c": count,
                    "g": geom_type,
                    "crs": original_crs,
                    "bbox": json.dumps(bbox),
                    "id": dataset_id,
                },
            )
            z = conn.execute(
                text("SELECT COALESCE(MAX(z_index), -1) + 1 FROM layers WHERE map_id = :m"),
                {"m": map_id},
            ).scalar()
            conn.execute(
                text(
                    "INSERT INTO layers (id, map_id, dataset_id, name, geometry_type, "
                    "style_json, filter_json, opacity, z_index, visible, created_at) VALUES "
                    "(:id, :map_id, :dataset_id, :name, :gt, CAST(:style AS json), NULL, "
                    "1.0, :z, true, now())"
                ),
                {
                    "id": str(uuid.uuid4()),
                    "map_id": map_id,
                    "dataset_id": dataset_id,
                    "name": name,
                    "gt": geom_type,
                    "style": json.dumps(style),
                    "z": z,
                },
            )
        return {"status": "ready", "features": count, "geometry_type": geom_type}
    except Exception as exc:
        message = str(exc)[:480]
        with engine.begin() as conn:
            conn.execute(
                text("UPDATE datasets SET status='error', error_message=:m WHERE id=:id"),
                {"m": message, "id": dataset_id},
            )
        raise
