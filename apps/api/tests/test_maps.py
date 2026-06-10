from httpx import AsyncClient


async def _register(client: AsyncClient, email: str = "owner@example.com") -> str:
    """Register a user (sets the session cookie) and return its CSRF token."""
    r = await client.post(
        "/api/auth/register", json={"email": email, "password": "password123", "name": "Owner"}
    )
    assert r.status_code == 201
    return r.json()["csrf_token"]


async def test_map_crud_and_autosave(client: AsyncClient) -> None:
    csrf = await _register(client)
    headers = {"x-csrf-token": csrf}

    # Create — defaults applied.
    r = await client.post("/api/maps", json={}, headers=headers)
    assert r.status_code == 201
    m = r.json()
    map_id = m["id"]
    assert m["title"] == "Untitled map"
    assert m["viewport"]["zoom"] == 1.5
    assert m["sharing_policy"] == "private"

    # Read.
    assert (await client.get(f"/api/maps/{map_id}")).status_code == 200

    # Autosave: PATCH viewport + title.
    new_vp = {"center": [10.0, 20.0], "zoom": 5, "bearing": 0, "pitch": 0}
    r = await client.patch(
        f"/api/maps/{map_id}", json={"viewport": new_vp, "title": "My map"}, headers=headers
    )
    assert r.status_code == 200
    assert r.json()["viewport"]["zoom"] == 5
    assert r.json()["title"] == "My map"

    # Reload restores the exact viewport (PRD §5.1 acceptance).
    r = await client.get(f"/api/maps/{map_id}")
    assert r.json()["viewport"]["center"] == [10.0, 20.0]

    # Dashboard list.
    r = await client.get("/api/maps")
    assert r.status_code == 200
    assert len(r.json()) == 1

    # Delete, then it's gone.
    assert (await client.delete(f"/api/maps/{map_id}", headers=headers)).status_code == 204
    assert (await client.get(f"/api/maps/{map_id}")).status_code == 404


async def test_create_requires_auth(client: AsyncClient) -> None:
    r = await client.post("/api/maps", json={})
    assert r.status_code == 401


async def test_write_requires_csrf(client: AsyncClient) -> None:
    await _register(client)
    r = await client.post("/api/maps", json={})  # authenticated, but no CSRF header
    assert r.status_code == 403
    assert r.json()["code"] == "forbidden"


async def test_row_level_authz_isolates_users(client: AsyncClient) -> None:
    # User A creates a map.
    csrf_a = await _register(client, "a@example.com")
    r = await client.post("/api/maps", json={}, headers={"x-csrf-token": csrf_a})
    map_id = r.json()["id"]
    await client.post("/api/auth/logout", headers={"x-csrf-token": csrf_a})

    # User B must not see or modify it (404 — don't leak existence).
    csrf_b = await _register(client, "b@example.com")
    assert (await client.get(f"/api/maps/{map_id}")).status_code == 404
    r = await client.patch(
        f"/api/maps/{map_id}", json={"title": "hijack"}, headers={"x-csrf-token": csrf_b}
    )
    assert r.status_code == 404
    # B's own dashboard is empty.
    assert (await client.get("/api/maps")).json() == []


async def test_basemap_fields_persist(client: AsyncClient) -> None:
    csrf = await _register(client)
    headers = {"x-csrf-token": csrf}
    created = await client.post("/api/maps", json={}, headers=headers)
    map_id = created.json()["id"]
    assert created.json()["basemap_id"] == "light"
    assert created.json()["basemap_labels"] is True
    assert created.json()["custom_basemap"] is None

    # Switch to a custom XYZ basemap + turn labels off.
    r = await client.patch(
        f"/api/maps/{map_id}",
        json={
            "basemap_id": "custom",
            "basemap_labels": False,
            "custom_basemap": {
                "url": "https://tiles.example.com/{z}/{x}/{y}.png",
                "attribution": "© Example",
            },
        },
        headers=headers,
    )
    assert r.status_code == 200
    body = r.json()
    assert body["basemap_id"] == "custom"
    assert body["basemap_labels"] is False
    assert body["custom_basemap"]["url"].endswith("{z}/{x}/{y}.png")

    # Reload persists it.
    again = await client.get(f"/api/maps/{map_id}")
    assert again.json()["custom_basemap"]["attribution"] == "© Example"


async def test_logo_url_set_and_clear(client: AsyncClient) -> None:
    csrf = await _register(client)
    headers = {"x-csrf-token": csrf}
    created = await client.post("/api/maps", json={}, headers=headers)
    map_id = created.json()["id"]
    assert created.json()["logo_url"] is None

    data_uri = (
        "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1"
        "HAwCAAAAC0lEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
    )
    r = await client.patch(f"/api/maps/{map_id}", json={"logo_url": data_uri}, headers=headers)
    assert r.status_code == 200
    assert r.json()["logo_url"] == data_uri

    # Sending null clears it.
    r = await client.patch(f"/api/maps/{map_id}", json={"logo_url": None}, headers=headers)
    assert r.status_code == 200
    assert r.json()["logo_url"] is None


async def test_duplicate_map(client: AsyncClient) -> None:
    csrf = await _register(client)
    headers = {"x-csrf-token": csrf}
    created = await client.post(
        "/api/maps", json={"title": "Original", "basemap_id": "dark"}, headers=headers
    )
    src_id = created.json()["id"]

    dup = await client.post(f"/api/maps/{src_id}/duplicate", json={}, headers=headers)
    assert dup.status_code == 201
    assert dup.json()["title"] == "Copy of Original"
    assert dup.json()["basemap_id"] == "dark"
    assert dup.json()["id"] != src_id

    # Both now appear in the dashboard.
    listing = await client.get("/api/maps")
    assert len(listing.json()) == 2


async def test_duplicate_requires_csrf(client: AsyncClient) -> None:
    csrf = await _register(client)
    created = await client.post("/api/maps", json={}, headers={"x-csrf-token": csrf})
    src_id = created.json()["id"]
    r = await client.post(f"/api/maps/{src_id}/duplicate", json={})
    assert r.status_code == 403


async def test_invalid_viewport_rejected(client: AsyncClient) -> None:
    csrf = await _register(client)
    r = await client.post(
        "/api/maps",
        json={"viewport": {"center": [0], "zoom": 5}},  # center must have 2 items
        headers={"x-csrf-token": csrf},
    )
    assert r.status_code == 422
    assert r.json()["code"] == "validation_error"
