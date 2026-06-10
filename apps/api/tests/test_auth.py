from httpx import AsyncClient

REG = {"email": "alice@example.com", "password": "password123", "name": "Alice"}


async def test_register_login_me_logout(client: AsyncClient) -> None:
    r = await client.post("/api/auth/register", json=REG)
    assert r.status_code == 201
    body = r.json()
    assert body["user"]["email"] == "alice@example.com"
    csrf = body["csrf_token"]

    # Session cookie is now in the client jar.
    r = await client.get("/api/auth/me")
    assert r.status_code == 200
    assert r.json()["name"] == "Alice"

    # Logout requires the CSRF token.
    assert (await client.post("/api/auth/logout")).status_code == 403
    r = await client.post("/api/auth/logout", headers={"x-csrf-token": csrf})
    assert r.status_code == 200

    # Cookie cleared => no longer authenticated.
    assert (await client.get("/api/auth/me")).status_code == 401


async def test_login_after_register(client: AsyncClient) -> None:
    reg = await client.post("/api/auth/register", json=REG)
    await client.post(
        "/api/auth/logout", headers={"x-csrf-token": reg.json()["csrf_token"]}
    )
    r = await client.post(
        "/api/auth/login", json={"email": REG["email"], "password": REG["password"]}
    )
    assert r.status_code == 200
    assert r.json()["user"]["email"] == REG["email"]


async def test_duplicate_register_conflicts(client: AsyncClient) -> None:
    await client.post("/api/auth/register", json=REG)
    r = await client.post("/api/auth/register", json=REG)
    assert r.status_code == 409
    assert r.json()["code"] == "conflict"


async def test_login_bad_password(client: AsyncClient) -> None:
    await client.post("/api/auth/register", json=REG)
    r = await client.post(
        "/api/auth/login", json={"email": REG["email"], "password": "wrong-pass"}
    )
    assert r.status_code == 401
    assert r.json()["code"] == "unauthorized"


async def test_me_requires_auth_uses_envelope(client: AsyncClient) -> None:
    r = await client.get("/api/auth/me")
    assert r.status_code == 401
    assert set(r.json().keys()) == {"error", "code", "detail"}


async def test_providers_empty_without_config(client: AsyncClient) -> None:
    r = await client.get("/api/auth/providers")
    assert r.json() == {"providers": []}


async def test_oauth_login_unconfigured_404(client: AsyncClient) -> None:
    r = await client.get("/api/auth/oauth/github/login", follow_redirects=False)
    assert r.status_code == 404
