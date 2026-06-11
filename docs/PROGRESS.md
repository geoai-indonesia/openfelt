# PROGRESS — living build log

> **Read this at the start of every session; update it at the end.** It is how project context survives across CLI sessions. Keep entries short and factual. Newest at the top of the Log.

## Current status
- **Phase:** Sprints 1–4 complete; **full Docker stack running** (api/web/worker/postgis/redis/minio).
- **Active sprint:** Sprint 4 done → next is **Sprint 5 (Table & Filters)** or **Sprint 8 (Collaboration)**.
- **Verified (real stack):** end-to-end ingest works — upload GeoJSON/CSV(lat-lng)/Shapefile-zip/KML → worker parses (pyogrio/GDAL) → reprojects to EPSG:4326 → **PostGIS `features`** → auto-styled `Layer` created → features served as GeoJSON (`ST_AsGeoJSON`). Confirmed via curl: 3-point GeoJSON → `ready`, bbox computed, layer `circle` style; CSV→points; polygon→polygon; invalid file → `error` w/ message; `.exe` → 400. API **30 tests** + mypy + ruff clean; web tsc/vitest(12)/eslint/build clean. Seed works on Postgres.
- **Dev loop:** iterate via Docker (`docker compose -f infra/docker-compose.yml up -d --build api` / `worker` / `web`). Note: running the API *locally* against the Docker DB fails in WSL (`localhost:5432` ≠ container) — always run the API inside Docker.
- **Next up:** finish OF-S3-4 hardening (worker resource limits/sandbox) + Sprint 4 (MVT tiling for large layers → ADR-003; full layer-panel management).

## Sprint checklist
Mark each story `[ ]` → `[~]` (in progress) → `[x]` (done, meets DoD). Keep IDs intact.

### Sprint 1 — Foundations I  (`[~]` = code-complete + tested locally; closes to `[x]` after a live `make up` demo)
- [~] OF-S1-1 One-command local dev stack — compose (web/api/worker/postgis/redis/minio), Makefile, seed, CI. _Pending: live `make up` run._
- [~] OF-S1-2 Authentication & sessions — email+password (argon2), DB sessions, CSRF, GitHub OAuth (Authlib), user+org bootstrap. Tested. _OAuth live flow untested (needs creds)._
- [~] OF-S1-3 Map document CRUD + autosave — POST/GET/PATCH/DELETE + list, row-level authz, `{error,code,detail}` envelope, debounced autosave in web. Tested (16 API tests).
- [~] OF-S1-4 Design system foundation — tokens (`packages/ui`), base components, `/styleguide` route. _Pending: Figma kit + automated contrast audit (palette designed to AA)._
- [x] ADR-001 stack/language + license — Python/FastAPI + Apache-2.0. See `docs/adr/`.

### Sprint 2 — Map Shell
- [~] OF-S2-1 MapLibre canvas & editor layout shell — real MapLibre GL canvas, floating-panel shell (toolbar/left/right-rail/bottom-handle), viewport autosave + restore. _Pending: live browser pan/zoom + 60fps check._
- [~] OF-S2-2 Basemaps — 5 built-ins (CARTO light/dark, OSM streets, Esri satellite, OpenTopoMap terrain) w/ attribution; label toggle (light/dark); custom XYZ basemap w/ SSRF-safe validation; all persisted. _Pending: live tile-render check._
- [~] OF-S2-3 Dashboard — list/search/open/**duplicate**/**delete**, basemap-tinted thumbnails. _Pending: real static-render thumbnails (needs worker + MinIO)._
- [x] OF-S2-4 Spike: CRDT architecture → **ADR-002** + map-document schema in `packages/shared/src/crdt.ts`. _Live 2-browser sync prototype folded into the S8 build (noted in ADR-002)._

### Sprint 3 — Ingest Core
- [~] OF-S3-1 Upload pipeline — multipart upload → MinIO, `Dataset` status machine (processing→ready/error), Celery enqueue. _Chunked/resumable upload deferred to S9 (PRD note)._
- [x] OF-S3-2 GDAL/OGR ingest worker (vector) — pyogrio/GeoPandas parse (GeoJSON/Shapefile-zip/KML/CSV), reproject→4326, batch insert to PostGIS, bbox/count, error taxonomy. Tested on real stack.
- [x] OF-S3-3 Layer creation, auto-extent & auto-style v0 — worker creates `Layer` w/ geometry-appropriate default style; client renders GeoJSON + flies to bbox; left-panel layer list (toggle/remove).
- [~] OF-S3-4 Ingest validation, limits & security — format/size validation, zip-slip-safe path + SSRF URL guard (`app/security/ingest.py`, unit-tested). _Worker CPU/mem/time sandbox limits + rate limiting → S12 hardening._

### Sprint 4 — Layers & Tiling
- [x] OF-S4-1 Vector tile server (MVT) → **ADR-003** — `GET /api/tiles/{dataset}/{z}/{x}/{y}.mvt` (ST_AsMVT, GIST-indexed, cached, authz'd); threshold 5000 → `LayerOut.tiled`; client renders tiled layers from a vector source + credentialed transformRequest. PG-integration-tested. _Cache invalidation on edit → S5._
- [x] OF-S4-2 Layer panel & stack management — drag-reorder (z_index), visibility, **solo**, inline rename, opacity slider, min/max zoom range; `PATCH/PUT` layer endpoints; live MapLibre apply (paint/visibility/zoom/order); persisted. _Grouping (P1) deferred._
- [x] OF-S4-3 Legend — auto-generated from style (symbol+label per visible layer); **Legend tab** previews the viewer.
- [x] OF-S4-4 Feature query API — `GET /datasets/{id}/features?bbox=&limit=&cursor=` with bbox filter (`&&` GIST) + stable keyset paging (`next_cursor`). PG-integration-tested.

### Sprint 5 — Table & Filters
- [ ] OF-S5-1 Table view
- [ ] OF-S5-2 Filtering (UI + live map sync)
- [ ] OF-S5-3 Selection sync & inline edit

### Sprint 6 — Styling
- [ ] OF-S6-1 Style editor framework & single style
- [ ] OF-S6-2 Categorical & graduated styling
- [ ] OF-S6-3 Heatmap & clustering
- [ ] OF-S6-4 Auto-style on upload

### Sprint 7 — Drawing
- [ ] OF-S7-1 Drawing engine & tool framework
- [ ] OF-S7-2 Geometry tools with measurement
- [ ] OF-S7-3 Editorial tools (text/marker/highlighter/image)
- [ ] OF-S7-4 Drawn elements in legend & table

### Sprint 8 — Collaboration
- [ ] OF-S8-1 Realtime sync of map document (CRDT)
- [ ] OF-S8-2 Presence
- [ ] OF-S8-3 Comments
- [ ] OF-S8-4 Sharing v1: roles, link share & viewer

### Sprint 9 — Breadth & Advanced Style
- [ ] OF-S9-1 URL & live-service ingest
- [ ] OF-S9-2 Extended formats & raster→COG
- [ ] OF-S9-3 OFSL advanced style language

### Sprint 10 — Spatial Analysis
- [ ] OF-S10-1 Analysis framework & job runner
- [ ] OF-S10-2 Core ops: buffer/join/dissolve/centroid
- [ ] OF-S10-3 Filter-by-shape & measure
- [ ] OF-S10-4 Summary statistics

### Sprint 11 — API & Publishing
- [ ] OF-S11-1 REST API + OpenAPI + tokens
- [ ] OF-S11-2 Exports (data + image)
- [ ] OF-S11-3 Embeds
- [ ] OF-S11-4 Folders/projects & version history

### Sprint 12 — Hardening, Docs & Education
- [ ] OF-S12-1 Performance & scale hardening
- [ ] OF-S12-2 Security & privacy hardening
- [ ] OF-S12-3 Accessibility & i18n
- [ ] OF-S12-4 Observability & deploy
- [ ] OF-S12-5 Docs, ADRs, API & OFSL reference
- [ ] OF-S12-6 Guided labs & sample datasets

## Decisions log (ADRs)
- **ADR-001** (Accepted, 2026-06-08) — Backend **Python/FastAPI** (uv, async SQLAlchemy 2.0, Alembic, Celery+Redis, Authlib+DB sessions); frontend React/TS/Vite/Zustand; license **Apache-2.0**. → `docs/adr/ADR-001-stack-language-and-license.md`
- **ADR-002** (Accepted, 2026-06-08) — **Yjs + y-websocket** realtime substrate; explicit CRDT-vs-PostGIS state boundary; per-map Y.Doc schema; snapshot-to-Postgres; awareness for presence; socket authz. → `docs/adr/ADR-002-crdt-substrate-and-state-boundary.md`
- **ADR-003** (Accepted, 2026-06-10) — **dynamic MVT from PostGIS** (`ST_AsMVT`, in-API; Martin sidecar later if needed); GeoJSON→MVT **threshold 5000** features; v1 tiles carry geometry+id only. → `docs/adr/ADR-003-tiling-strategy-and-threshold.md`

## Log (newest first)
- _2026-06-11_ — **Editor UX: layer list + contextual inspector + zoom-to-layer (Sprint 4 polish).** Split the heavy expandable layer rows into the Felt/Carto pattern: a **compact left list** (grip · type swatch · name · `tiles` badge · hover zoom-to · visibility; row click selects) plus a new **right `LayerInspector`** panel (rename, opacity, visible zoom range, zoom-to / show-only / remove) — leaves room for Sprint 6 categorical/graduated styling. **Zoom-to-layer** plumbed end-to-end: `Dataset.bbox` (already stored by the worker) now surfaces on `LayerOut.bbox` → `Layer.bbox` and drives `fitBbox`. **MapCanvas perf fix:** only `setData` when the GeoJSON ref actually changed and only `moveLayer` when draw order changed (was re-uploading + reordering on every opacity tick → jank). Also: map-shell drag-over now ignores internal layer-reorder drags (only reacts to OS `Files`). All gates green — web tsc/eslint + 12 vitest, API ruff/mypy + 37 pytest.
- _2026-06-11_ — **Sprint 4 complete (layer panel + legend + feature query).** OF-S4-2: `PATCH /maps/{id}/layers/{lid}` + `PUT .../order`; rich left panel (drag-reorder, visibility, solo, inline rename, opacity slider, min/max zoom) with optimistic local state + debounced persist; MapCanvas now applies opacity/visibility/zoom-range and enforces draw order (moveLayer) live. OF-S4-3: auto-generated Legend + Layers/Legend tabs. OF-S4-4: feature query `?bbox=&cursor=` (GIST `&&` + keyset paging). API **37 tests** (incl. 7 PG integration), web 12 — all green; ruff/mypy/eslint/tsc clean.
- _2026-06-11_ — **Closed the geo test-coverage gap + meaningful CI.** Worker **unit tests** (9) for parsing/reproject/Z-flatten/style (no DB). **PostGIS integration tests** (4) for the feature GeoJSON (`ST_AsGeoJSON`), MVT tiles (`ST_AsMVT`), tiling threshold, and tile authz — run against an **ephemeral PostgreSQL+PostGIS** spun up per session from local binaries (Popen + asyncpg; no Docker/sudo), or `TEST_DATABASE_URL` when set. CI (`.github/workflows/ci.yml`) now has a **PostGIS service** for the api job + a worker job. **API 34 tests** (30 sqlite unit + 4 PG integration), worker 9, web 12 — all green; ruff/mypy/eslint/tsc clean. Also: 5 editor UI fixes (scrollable layer panel, redesigned rows, long-title field, GEOAI INDONESIA attribution, inline map controls + locate-me). **Checkpoint committed** (3 commits) earlier.
- _2026-06-10_ — **Sprint 4 start (MVT tiling) + ingest bug fixes.** **ADR-003** + MVT tile server (`/api/tiles/...mvt` via `ST_AsMVT`, threshold 5000, `LayerOut.tiled`); client renders tiled layers from a vector source with credentialed `transformRequest`. Verified: 6000-feature layer → tiled, 43KB MVT tile. **Fixed 2 reported bugs:** (1) data wiped on basemap change → switched to MapLibre `setStyle` **transformStyle** which carries data sources/layers into the new style atomically (no race); (2) `Geometry has Z dimension` → worker now `force_2d` on ingest (3D GeoJSON verified ingesting, stored 2D). API 30 tests + mypy + ruff; web tsc + eslint clean.
- _2026-06-10_ — **Sprint 3 (Ingest) on the real Docker stack.** Brought up the full `make up` stack (PostGIS/Redis/MinIO/worker). Added `Dataset`/`Layer` + PostGIS `Feature` (GeoAlchemy2) models + migration 0004 (dialect-aware: real geometry on PG, degraded on sqlite); `app/storage.py` (boto3/MinIO) + `app/jobs.py` (Celery enqueue); routers for upload / dataset-status / features / layers; worker ingest task (`worker/ingest.py`: GeoPandas/pyogrio parse → reproject → PostGIS → auto-style → layer). Web: GeoJSON layer rendering in `MapCanvas`, drag-and-drop + “Add data”, uploads tray, layer list, fly-to-extent. **Fixed Postgres-only bug:** `Map.updated_at` was tz-naive → asyncpg DataError (sqlite masked it); added `redis` to API deps (Celery broker). Verified the whole pipeline end-to-end via curl (GeoJSON/CSV/polygon/invalid/.exe). API 30 tests / web 12 tests, all gates green.
- _2026-06-09_ — **Sprint 2 tweaks + Sprint 3 start.** Editor tweaks (live, verified): per-project **logo upload** (`maps.logo_url`, data-URI, migration 0003); basemap picker is now a **stacked-layers icon** button; **table icon** moved into the toolbar (bottom-center handle removed); added **Google** roadmap basemap (`mt{0-3}.google.com/vt/lyrs=m`, CORS-clean). Also hardened `MapCanvas` (ResizeObserver + visible error banner + style-change guard) to fix a blank-basemap report. **Sprint 3 (Ingest) started:** ingest-security guardrails `app/security/ingest.py` (format/size validation, zip-slip-safe extraction, SSRF URL guard) with full tests (OF-S3-4 core). API now **30 tests**; web **12 tests** (+8 basemap). Full ingest pipeline (resumable upload → GDAL/OGR worker → PostGIS Feature store → MVT → auto-style) still needs the Docker stack (PostGIS + MinIO + worker).
- _2026-06-08_ — **Sprint 2.** Real **MapLibre GL** canvas + master-§5 floating-panel editor shell (OF-S2-1); **basemap registry** (5 open built-ins + label toggle + custom XYZ with SSRF-safe validation), persisted via new `maps.basemap_labels`/`custom_basemap_json` columns (migration 0002) (OF-S2-2); dashboard **duplicate** (`POST /maps/{id}/duplicate`) + **delete** + basemap-tinted thumbnails (OF-S2-3); **ADR-002** + CRDT doc schema in `packages/shared` (OF-S2-4). API 19 tests green; web tsc/vitest/eslint/build green. Deployed locally on sqlite (api:8000, web:5173) and verified end-to-end via curl.
- _2026-06-08_ — **Sprint 1 scaffold.** Created the monorepo (`apps/{api,web,worker}`, `packages/{shared,ui}`, `infra/`), one-command Docker stack, and CI. Built: FastAPI API (auth+sessions+CSRF, org bootstrap, map CRUD+autosave, row-level authz, error envelope, health, OpenAPI) with Alembic migration and 16 passing pytest; React/Vite web (auth, dashboard, map shell w/ autosave, styleguide); design-system tokens+components; Celery worker scaffold w/ health. Merged **ADR-001**. All local quality gates green (pytest/mypy/ruff, tsc/vitest/eslint/vite build). **Doc housekeeping:** moved `CLAUDE.md`/`README.md` to repo root, reorganized specs into `docs/agile|adr|context/` (matching `INDEX.md`), de-duped the PRD (removed identical `OpenFelt-PRD.md`), fixed cross-links. _Not done:_ live `make up` demo (Docker compose unavailable in session).
- _YYYY-MM-DD_ — Project context docs created (PRD, sprints, CLAUDE.md). Build not yet started.
