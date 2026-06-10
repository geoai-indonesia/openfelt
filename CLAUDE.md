# CLAUDE.md — OpenFelt project context

> This file is auto-loaded by Claude Code at the start of every session. It orients you (the coding agent) to the project. **Read it fully, then read the specific sprint file before implementing anything.** Keep this file accurate as the project evolves.

---

## 1. What this project is

**OpenFelt** is a free, open-source, cloud-native **collaborative web mapping platform** — a clean-room replication of [Felt](https://felt.com/) built as an educational artifact. Users upload geographic data, style and analyze it, draw and annotate, and collaborate in real time from the browser, with no GIS expertise required. The codebase itself is a teaching deliverable: it must stay readable, modular, well-documented, and runnable locally in under 30 minutes.

**Clean-room rule (non-negotiable):** Implement only from the specs in `docs/` and from open standards (GeoJSON, OGC, MVT, GDAL) and open-source libraries. **Never copy Felt's proprietary code, assets, or text.** Felt is the behavioral reference, not a source.

---

## 2. Sources of truth — read these before coding

| Doc | Purpose | When to read |
|---|---|---|
| `docs/PRD.md` | The full product requirements: vision, features, data model, API surface, NFRs, architecture | Skim once; consult sections as referenced |
| `docs/agile/00-Master-Agile-Plan.md` | Epics, story-point scale, **labels, Definition of Ready/Done, design system, dependency graph** | Read before starting any sprint |
| `docs/agile/01..12-Sprint-*.md` | Per-sprint stories with acceptance criteria, **design spec, technical spec, sub-tasks** | Read the relevant file in full before implementing its stories |
| `docs/PROGRESS.md` | Living build log — what's done, what's in progress, decisions made | Read at session start; **update at session end** |
| `docs/adr/` | Architecture Decision Records (you create these as you decide) | Read existing; add new for any architectural choice |

**Rule:** The markdown specs are canonical. If code and spec disagree, the spec wins (or update the spec deliberately with a note). Do not invent features not in the PRD without flagging it.

---

## 3. Where we are (current status)

**Phase: Sprints 1–2 built & running locally (sqlite).** In place: monorepo + one-command stack, auth+sessions, map CRUD+autosave, design system (S1); **real MapLibre canvas + editor shell, basemaps (built-in/custom/labels), dashboard duplicate/delete, ADR-002 CRDT schema** (S2). **ADR-001 + ADR-002 merged.** Backend 19 tests; web tsc/vitest/eslint/build all green. **Next: Sprint 3 — Ingest Core**, which is the point to bring up the full Docker stack (it needs PostGIS + MinIO + the worker). Read `docs/PROGRESS.md` before assuming anything.

---

## 4. Architecture — the rules you must not break

These are the load-bearing decisions from `docs/PRD.md` §4–§5. Violating them causes rework or breaks core guarantees.

1. **CRDT boundary (most important).** The collaborative **map document** — layers, styles, filters, drawn elements, basemap, legend, viewport defaults, comments — lives in the CRDT (Yjs). **Bulk feature geometry of uploaded datasets lives in PostGIS / vector tiles and is referenced by ID only.** Never put dataset geometry into the CRDT. (PRD §5.7, ADR-002)
2. **Mandatory tiling for large data.** Layers above a feature-count threshold are served as **MVT vector tiles from PostGIS**, not shipped as GeoJSON. The client renders with MapLibre. This protects the 60-fps / large-data perf budget. (PRD §4.4, §8; ADR-003)
3. **Canonical CRS.** Store geometry in **EPSG:4326**; display in **EPSG:3857**. Reproject on ingest via GDAL and record the original CRS. (PRD §4.5)
4. **Sandboxed, safe ingest.** All file parsing runs in sandboxed workers (untrusted input). Guard against zip-slip; enforce resource limits. (PRD §8)
5. **No SSRF on URL ingest.** Validate/allowlist external URLs; deny internal/private ranges. (PRD §8)
6. **Authorization everywhere.** Row-level authz on every map/dataset for both REST and the WebSocket. Share tokens are scoped and expiring. (PRD §8, §5.9)

---

## 5. Tech stack (locked in ADR-001)

- **Client:** React + TypeScript + Vite, MapLibre GL JS (WebGL maps, from S2), **Zustand** for state.
- **API:** **Python + FastAPI** (async SQLAlchemy 2.0 + Alembic), auto-generated OpenAPI. Managed with **uv**.
- **Auth:** **Authlib** (OIDC/OAuth2) + first-party DB-backed sessions, **argon2** passwords, CSRF double-submit.
- **Realtime/CRDT:** Yjs + WebSocket provider (from S8; substrate decided in ADR-002).
- **Database:** PostgreSQL + PostGIS (GIST spatial index; GIN on JSONB attributes).
- **Object storage:** S3-compatible (MinIO for local).
- **Tiling:** `ST_AsMVT` in-API first, Martin sidecar if needed (ADR-003, S4); GDAL for raster→COG.
- **Ingest/geoprocessing:** GDAL/OGR, GeoPandas/Shapely, GPSBabel (worker, from S3).
- **Async jobs:** **Celery + Redis**.
- **Deploy:** Docker Compose (dev) → Kubernetes/Helm (prod).
- **License:** **Apache-2.0** (permissive, maximizes educational reuse).

Use only libraries with permissive/compatible open-source licenses. Full rationale in `docs/adr/ADR-001-stack-language-and-license.md`.

---

## 6. Target repository structure

```
openfelt/
  CLAUDE.md                ← you are here
  README.md
  docs/                    ← canonical specs (PRD, agile, ADRs, progress)
  apps/
    web/                   ← React + MapLibre client
    api/                   ← REST API + WebSocket gateway
    worker/                ← ingest / tiling / analysis jobs
  packages/
    shared/                ← shared TypeScript types, CRDT doc schema, style IR
    ui/                    ← design-system components + tokens
  infra/
    docker-compose.yml     ← one-command local stack
    helm/                  ← production deploy
  labs/                    ← guided educational exercises + sample datasets
```

Keep module boundaries clean — they are part of the teaching value. Cross-cutting types go in `packages/shared`.

---

## 7. How to work a task (the loop)

1. **Read** `docs/PROGRESS.md`, then the target sprint file in `docs/agile/`. Find the story (ID like `OF-S3-2`).
2. **Confirm Definition of Ready** (master plan §4.4): clear AC, design spec attached, API contract drafted, deps met.
3. **Plan** the change against the story's Technical spec and Sub-tasks. Respect the §4 architecture rules.
4. **Implement** a vertical slice (data + API + UI as the story requires). Small, reviewable commits.
5. **Test:** unit + integration; meet the relevant perf/security/a11y gate (master plan §7). Don't mark done with failing tests.
6. **Check Definition of Done** (master plan §4.5): reviewed, tested, OpenAPI updated, telemetry added, docs/ADR updated, demoable.
7. **Record:** add/update an ADR for any architectural decision; **update `docs/PROGRESS.md`** with what changed and what's next.

Follow the build order in the dependency graph (master plan §6). Do not start a sprint whose dependencies aren't met.

---

## 8. Conventions

**Language:** TypeScript everywhere it's an option; strict mode on. **Style:** enforced by linter/formatter (set up in Sprint 1) — run it before committing. **Tests:** colocate; integration tests for API + ingest; a few end-to-end for critical flows; hold the coverage gate. **Commits:** Conventional Commits (`feat:`, `fix:`, `chore:`, `docs:`) referencing the story ID (e.g., `feat(ingest): OF-S3-2 GDAL vector worker`). **Branches:** `s{n}/{story-id}-short-desc`. **Errors (API):** consistent `{error, code, detail}` envelope. **Labels/IDs:** keep the `OF-S{n}-{m}` story IDs as the link between code, commits, and the spec.

---

## 9. Commands

> Stack: **Python/FastAPI** API+worker (managed with `uv`), **React/TS/Vite** web + TS packages (managed with `pnpm`). See `Makefile` for the full list (`make help`).

```bash
# Local dev — one command, full stack (web, api, worker, postgis, redis, minio)
make up                     # = docker compose -f infra/docker-compose.yml up
make migrate                # alembic upgrade head
make seed                   # demo users + sample map (login: maya@openfelt.dev / openfelt123)

# Install deps (local, non-docker)
make install                # pnpm install  +  (cd apps/api && uv sync)

# Per-app dev servers
make api-dev                # uvicorn on :8000  (OpenAPI at /docs)
make web-dev                # vite on :5173
make worker-dev             # celery worker + health on :8001

# Quality gates
make test                   # api: pytest   |   web: vitest
make lint                   # api: ruff      |   js: eslint
make typecheck              # api: mypy      |   ts: tsc
make fmt                    # ruff format + prettier
```

API tests run on in-memory sqlite (no Postgres needed): `cd apps/api && uv run pytest`.

---

## 10. Guardrails — do NOT

- Put uploaded-dataset geometry into the CRDT (see §4.1).
- Ship large layers as raw GeoJSON instead of tiles (see §4.2).
- Fetch user-supplied URLs without SSRF protection (see §4.5/§5).
- Parse uploaded files outside the sandboxed worker (see §4.4).
- Skip authorization on any map/dataset route or socket connection (see §4.6).
- Copy any code/text/assets from Felt or other proprietary sources (clean-room, §1).
- Add features not in `docs/PRD.md` without flagging the deviation in your response and `docs/PROGRESS.md`.
- Mark a story done with failing tests or an unmet perf/security/a11y gate.

---

## 11. Glossary (quick)

**MVT** vector tile format · **COG** Cloud-Optimized GeoTIFF · **CRDT** conflict-free replicated data type (Yjs) · **CRS** coordinate reference system (EPSG:4326 store / 3857 display) · **PostGIS** spatial Postgres · **OFSL** OpenFelt Style Language (our styling grammar, Sprint 9) · **IR** the internal style representation that compiles to MapLibre. Full glossary in `docs/PRD.md` Appendix A.

---

_Keep this file lean and current. When architecture changes, update §4 and add an ADR. When the stack is scaffolded, fill §9. This file is the agent's map of the territory — stale context here costs every future session._
