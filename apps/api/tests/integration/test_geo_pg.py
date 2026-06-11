"""PostGIS integration tests: feature GeoJSON (ST_AsGeoJSON), MVT tiles
(ST_AsMVT), and the GeoJSON↔MVT tiling threshold (ADR-003)."""

import json
import uuid

from sqlalchemy import text

POINTS = [
    (106.82, -6.17, {"name": "A"}),
    (106.85, -6.21, {"name": "B"}),
    (106.79, -6.25, {"name": "C"}),
]


async def _register(client, email: str) -> tuple[str, str]:
    r = await client.post(
        "/api/auth/register", json={"email": email, "password": "password123", "name": "IT"}
    )
    assert r.status_code == 201, r.text
    body = r.json()
    return body["csrf_token"], body["user"]["id"]


async def _org_id(sessionmaker, user_id: str) -> str:
    async with sessionmaker() as s:
        result = await s.execute(
            text("SELECT org_id FROM memberships WHERE user_id = :u"), {"u": user_id}
        )
        return str(result.scalar_one())


async def _new_map(client, csrf: str) -> str:
    r = await client.post("/api/maps", json={}, headers={"x-csrf-token": csrf})
    assert r.status_code == 201
    return r.json()["id"]


async def _seed_dataset(sessionmaker, org_id: str, map_id: str, *, feature_count: int = 3) -> str:
    """Insert a ready dataset + 3 point features + a layer (the worker's output)."""
    dataset_id = str(uuid.uuid4())
    async with sessionmaker() as s:
        await s.execute(
            text(
                "INSERT INTO datasets (id, org_id, name, source_type, status, feature_count, "
                "geometry_type, created_at) VALUES "
                "(:id, :org, 'test.geojson', 'upload', 'ready', :fc, 'Point', now())"
            ),
            {"id": dataset_id, "org": org_id, "fc": feature_count},
        )
        for lng, lat, props in POINTS:
            await s.execute(
                text(
                    "INSERT INTO features (id, dataset_id, geometry, properties) VALUES "
                    "(:id, :ds, ST_SetSRID(ST_MakePoint(:lng, :lat), 4326), CAST(:p AS jsonb))"
                ),
                {
                    "id": str(uuid.uuid4()),
                    "ds": dataset_id,
                    "lng": lng,
                    "lat": lat,
                    "p": json.dumps(props),
                },
            )
        await s.execute(
            text(
                "INSERT INTO layers (id, map_id, dataset_id, name, geometry_type, style_json, "
                "opacity, z_index, visible, created_at) VALUES "
                "(:id, :map, :ds, 'test', 'Point', CAST(:st AS json), 1.0, 0, true, now())"
            ),
            {
                "id": str(uuid.uuid4()),
                "map": map_id,
                "ds": dataset_id,
                "st": json.dumps({"type": "circle", "color": "#2f64e6"}),
            },
        )
        await s.commit()
    return dataset_id


async def test_features_endpoint_returns_geojson(pg) -> None:
    client, sm = pg
    csrf, uid = await _register(client, "feat@test.dev")
    org = await _org_id(sm, uid)
    map_id = await _new_map(client, csrf)
    dataset_id = await _seed_dataset(sm, org, map_id)

    r = await client.get(f"/api/datasets/{dataset_id}/features")
    assert r.status_code == 200
    fc = r.json()
    assert fc["type"] == "FeatureCollection"
    assert len(fc["features"]) == 3
    assert fc["features"][0]["geometry"]["type"] == "Point"
    assert fc["features"][0]["properties"]["name"] in {"A", "B", "C"}


async def test_mvt_tile(pg) -> None:
    client, sm = pg
    csrf, uid = await _register(client, "tile@test.dev")
    org = await _org_id(sm, uid)
    map_id = await _new_map(client, csrf)
    dataset_id = await _seed_dataset(sm, org, map_id)

    # whole-world tile contains all features
    r = await client.get(f"/api/tiles/{dataset_id}/0/0/0.mvt")
    assert r.status_code == 200
    assert r.headers["content-type"] == "application/vnd.mapbox-vector-tile"
    assert len(r.content) > 0
    assert b"features" in r.content  # MVT layer name

    # a tile over Europe has nothing → 204
    r2 = await client.get(f"/api/tiles/{dataset_id}/6/33/22.mvt")
    assert r2.status_code == 204


async def test_tiling_threshold(pg) -> None:
    client, sm = pg
    csrf, uid = await _register(client, "tiled@test.dev")
    org = await _org_id(sm, uid)

    small_map = await _new_map(client, csrf)
    await _seed_dataset(sm, org, small_map, feature_count=3)
    small = (await client.get(f"/api/maps/{small_map}/layers")).json()
    assert small[0]["tiled"] is False

    big_map = await _new_map(client, csrf)
    await _seed_dataset(sm, org, big_map, feature_count=6000)
    big = (await client.get(f"/api/maps/{big_map}/layers")).json()
    assert big[0]["tiled"] is True
    assert big[0]["feature_count"] == 6000


async def test_layer_update_and_reorder(pg) -> None:
    client, sm = pg
    csrf, uid = await _register(client, "lyr@test.dev")
    org = await _org_id(sm, uid)
    map_id = await _new_map(client, csrf)
    await _seed_dataset(sm, org, map_id)
    await _seed_dataset(sm, org, map_id)
    headers = {"x-csrf-token": csrf}

    layers = (await client.get(f"/api/maps/{map_id}/layers")).json()
    assert len(layers) == 2
    lid = layers[0]["id"]

    r = await client.patch(
        f"/api/maps/{map_id}/layers/{lid}",
        json={"name": "Renamed", "opacity": 0.5, "visible": False, "min_zoom": 4},
        headers=headers,
    )
    assert r.status_code == 200
    assert r.json()["name"] == "Renamed"
    assert r.json()["opacity"] == 0.5
    assert r.json()["visible"] is False
    assert r.json()["min_zoom"] == 4

    # persists across reload
    again = (await client.get(f"/api/maps/{map_id}/layers")).json()
    by_id = {layer["id"]: layer for layer in again}
    assert by_id[lid]["name"] == "Renamed"

    # reorder
    ids = [layer["id"] for layer in again]
    reordered = list(reversed(ids))
    r = await client.put(
        f"/api/maps/{map_id}/layers/order", json={"order": reordered}, headers=headers
    )
    assert r.status_code == 200
    assert [layer["id"] for layer in r.json()] == reordered


async def test_features_bbox_and_paging(pg) -> None:
    client, sm = pg
    csrf, uid = await _register(client, "bbox@test.dev")
    org = await _org_id(sm, uid)
    map_id = await _new_map(client, csrf)
    ds = await _seed_dataset(sm, org, map_id)  # 3 points near Jakarta

    covering = (await client.get(f"/api/datasets/{ds}/features?bbox=106,-7,108,-5")).json()
    assert len(covering["features"]) == 3
    europe = (await client.get(f"/api/datasets/{ds}/features?bbox=0,40,10,50")).json()
    assert len(europe["features"]) == 0

    page1 = (await client.get(f"/api/datasets/{ds}/features?limit=2")).json()
    assert len(page1["features"]) == 2
    assert page1["next_cursor"] is not None
    page2 = (
        await client.get(f"/api/datasets/{ds}/features?limit=2&cursor={page1['next_cursor']}")
    ).json()
    assert len(page2["features"]) == 1
    assert page2["next_cursor"] is None


async def test_bad_bbox_is_400(pg) -> None:
    client, sm = pg
    csrf, uid = await _register(client, "badbbox@test.dev")
    org = await _org_id(sm, uid)
    map_id = await _new_map(client, csrf)
    ds = await _seed_dataset(sm, org, map_id)
    r = await client.get(f"/api/datasets/{ds}/features?bbox=oops")
    assert r.status_code == 400


async def test_tile_requires_auth(pg) -> None:
    client, sm = pg
    csrf, uid = await _register(client, "auth@test.dev")
    org = await _org_id(sm, uid)
    map_id = await _new_map(client, csrf)
    dataset_id = await _seed_dataset(sm, org, map_id)

    await client.post("/api/auth/logout", headers={"x-csrf-token": csrf})
    r = await client.get(f"/api/tiles/{dataset_id}/0/0/0.mvt")
    assert r.status_code == 401
