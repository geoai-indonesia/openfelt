# OpenFelt API

FastAPI service: auth + sessions, organizations, and map CRUD (Sprint 1).
Async SQLAlchemy 2.0 + Alembic + PostGIS. OpenAPI at `/docs`.

## Layout
```
app/
  main.py            app assembly, middleware, request logging
  config.py          12-factor settings (pydantic-settings)
  db.py              async engine + session dependency
  core/errors.py     {error, code, detail} envelope + handlers
  models/            ORM: Organization, User, Membership, OAuthAccount, Session, Map
  schemas/           Pydantic request/response models
  security/          passwords (argon2), sessions, CSRF, OAuth (Authlib), deps
  services/          bootstrap (user+org), authz (row-level checks)
  routers/           health, auth, maps
  seed.py            demo users + sample map
migrations/          Alembic (sync driver)
tests/               pytest on in-memory sqlite (no Postgres needed)
```

## Develop
```bash
uv sync
uv run uvicorn app.main:app --reload   # http://localhost:8000/docs
uv run pytest                          # 16 tests, runs on sqlite
uv run ruff check . && uv run mypy app
```

## Auth model (Sprint 1)
Opaque session token in an httpOnly cookie (only its SHA-256 is stored). A
per-session CSRF token must be echoed in `X-CSRF-Token` on POST/PATCH/DELETE.
Password sign-in (argon2) + optional GitHub OAuth. Every map route enforces
row-level authorization via `services/authz.py`.
