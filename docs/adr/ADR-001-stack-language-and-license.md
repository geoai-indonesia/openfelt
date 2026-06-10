# ADR-001: Backend language, reference stack & license

- **Status:** Accepted
- **Date:** 2026-06-08
- **Deciders:** OpenFelt founding team
- **Related:** PRD §4.2, §14 (open questions); Master Plan §1; Sprint 1 (OF-S1-1)

## Context

The PRD (§4.2) and `CLAUDE.md` §5 leave three foundational choices open that must
be locked before Sprint 1 code, because every later sprint inherits them:

1. **API language** — Node.js (NestJS/Fastify) **or** Python (FastAPI), committed
   org-wide (PRD §14).
2. The **concrete reference stack** behind the PRD's recommendations.
3. The **open-source license** — permissive Apache-2.0 vs copyleft AGPL-3.0 (PRD §14),
   "given the SaaS-style nature."

Forces:

- The platform is **geospatial-heavy**: ingest, reprojection, tiling, and analysis
  (Sprints 3, 4, 9, 10) lean on GDAL/OGR, Shapely/GeoPandas, rasterio, and PostGIS.
  These are first-class in the **Python** ecosystem; their Node equivalents are
  thinner bindings over the same C libraries.
- The project is an **educational artifact** first (Master Plan, PRD §11). The
  backend should read clearly to students and be easy to self-host for free.
- The **realtime/CRDT** core (Yjs, Sprint 8) and the whole client are JavaScript/TS
  regardless — so some JS/TS in the stack is unavoidable on the web side.
- Async heavy jobs (PRD §4.2) need a mature queue. Celery (Python) and BullMQ (Node)
  are both viable; Celery pairs naturally with a Python worker that also hosts GDAL.

## Decision

**API & workers: Python 3.12 + FastAPI.** Frontend & shared types: **TypeScript**.
Concretely, the reference stack is:

| Layer | Choice | Notes |
|---|---|---|
| API framework | **FastAPI** (+ Uvicorn) | Async, typed, auto-generates OpenAPI (PRD §5.10) |
| ORM / migrations | **SQLAlchemy 2.0 (async)** + **Alembic** | `asyncpg` driver; `GeoAlchemy2` for PostGIS geometry from Sprint 3 |
| Validation | **Pydantic v2** + **pydantic-settings** | 12-factor config (OF-S1-1) |
| Auth | **Authlib** (OIDC/OAuth2 client) + first-party DB-backed sessions, **argon2** password hashing | Self-hostable, no paid SaaS dependency; OIDC providers pluggable |
| Async jobs | **Celery** + **Redis** broker | Worker container also hosts GDAL/OGR (Sprint 3) |
| Database | **PostgreSQL 16 + PostGIS 3.4** | GIST spatial + GIN JSONB indexes (PRD §6) |
| Object storage | **MinIO** (S3-compatible) locally | `boto3`/`aioboto3` client |
| Tiling | **`ST_AsMVT`** in-API first; **Martin** sidecar if needed | Decided properly in ADR-003 (Sprint 4) |
| Client | **React + TypeScript + Vite + MapLibre GL JS**, **Zustand** | Per PRD §4.2 |
| Realtime | **Yjs** + `y-websocket` | CRDT boundary decided in ADR-002 (Sprint 2) |
| Lint/format | **Ruff** (Python), **ESLint + Prettier** (TS) | |
| Test | **pytest** + httpx (API), **Vitest** (web) | |
| Package mgmt | **uv** (Python), **pnpm** workspaces (JS/TS) | |
| Deploy | **Docker Compose** (dev) → **Helm/Kubernetes** (prod) | |

**License: Apache-2.0.**

Rationale for language: the platform's hardest, most differentiated work is
geospatial processing, where Python's libraries (GDAL/OGR, Shapely, GeoPandas,
rasterio, pyproj) are the mature, canonical tools the PRD already names. FastAPI
gives us typed request/response models and a generated OpenAPI spec "for free,"
directly serving PRD §5.10. We accept a **two-language** system (Python backend,
TypeScript frontend + CRDT) because the frontend and Yjs are JS-native no matter
what; the seam is the typed REST/WS contract, which we keep honest with generated
OpenAPI types in `packages/shared`.

Rationale for license: as a **teaching** project whose explicit goal is forks,
reuse in courses, and student extension, **permissive Apache-2.0** minimizes
adoption friction, includes an express patent grant, and is compatible with the
permissively-licensed dependency set (MapLibre BSD, FastAPI/Starlette MIT, GDAL
MIT/X). AGPL-3.0 would better deter closed-source SaaS forks, but that protection
is not a goal here and its copyleft would deter the classroom reuse we want.

## Consequences

**Positive**
- Geospatial sprints (3, 4, 9, 10) use first-class libraries with minimal glue.
- OpenAPI is generated from the API tier, keeping PRD §5.10 / §7 cheap to honor.
- One worker image (Python + GDAL) serves ingest, tiling helpers, and analysis.
- Permissive license maximizes the educational-adoption success metric (PRD §1.5).

**Negative / trade-offs**
- **Two languages** means a typed contract seam to maintain (mitigated: generate
  TS types from OpenAPI into `packages/shared`; CI checks drift).
- The CRDT/realtime service is JS (`y-websocket`), so it runs as its own process
  rather than inside the Python API — an extra service in compose (acceptable; it
  is independently scalable per PRD §8 anyway).
- Apache-2.0 permits proprietary SaaS forks; if that becomes a concern, relicensing
  new code to AGPL-3.0 is possible but not retroactive — revisit before any hosted
  offering (PRD §12).

**Follow-ups**
- ADR-002 — CRDT substrate & state boundary (Sprint 2, OF-S2-4).
- ADR-003 — tiling strategy & feature-count threshold (Sprint 4, OF-S4-1).
- `packages/shared`: wire OpenAPI → TS type generation when the API stabilizes.
- Add `NOTICE` and per-file license headers as part of Sprint 12 docs hardening.
