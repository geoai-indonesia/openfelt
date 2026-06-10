# OpenFelt

An open-source, cloud-native **collaborative web mapping platform** — a clean-room replication of [Felt](https://felt.com/), built as an educational project. Upload geographic data, style and analyze it, draw and annotate, and collaborate in real time, all from the browser.

> **Status:** Sprint 1 (Foundations) scaffolded — auth, map CRUD, the one-command dev stack, and the design system are in place; ADR-001 merged. See [`docs/PROGRESS.md`](docs/PROGRESS.md).

## What's here
The **project specification and delivery plan** plus the **Sprint 1 application scaffold**. Code is added sprint by sprint per the plan in [`docs/`](docs/INDEX.md).

```
apps/   api (FastAPI) · web (React+Vite) · worker (Celery)
packages/  shared (TS types) · ui (design system)
infra/  docker-compose.yml · postgres init
docs/   PRD · agile/ · adr/ · context/ · PROGRESS.md
```

- [`CLAUDE.md`](CLAUDE.md) — context for the AI coding agent (read first if you're building with the CLI).
- [`docs/PRD.md`](docs/PRD.md) — full product requirements.
- [`docs/agile/`](docs/agile/00-Master-Agile-Plan.md) — agile plan + 12 detailed sprint backlogs.
- [`docs/PROGRESS.md`](docs/PROGRESS.md) — living build log.
- [`docs/adr/`](docs/adr/) — architecture decision records.

## Core idea
A map is a live, multiplayer document (like Google Docs / Figma, for maps). The architecture keeps collaborative editorial state in a CRDT while bulk geospatial data lives in PostGIS and is served as vector tiles — see [`docs/PRD.md`](docs/PRD.md) §4–5 and the rules in [`CLAUDE.md`](CLAUDE.md) §4.

## Tech stack
React + TypeScript + Vite + MapLibre · **Python + FastAPI** API + Celery worker · Yjs (realtime, from S8) · PostgreSQL + PostGIS · S3/MinIO · GDAL/OGR (from S3) · Redis · Docker Compose → Kubernetes. Decision: [`docs/adr/ADR-001`](docs/adr/ADR-001-stack-language-and-license.md).

## Building with a terminal AI agent
This repo is structured for Claude Code (Opus 4.8). Open a terminal in the repo root and start the agent — it auto-loads `CLAUDE.md`. See [`docs/context/USING-CLAUDE-CODE.md`](docs/context/USING-CLAUDE-CODE.md).

## Getting started
Prerequisites: Docker + Docker Compose. Then:
```bash
make up        # full stack: web :5173 · api :8000 (/docs) · worker :8001 · postgis · redis · minio
make migrate   # apply DB migrations
make seed      # demo users + a sample map  → login: maya@openfelt.dev / openfelt123
```
Develop without Docker (`make install` first): `make api-dev`, `make web-dev`. Run gates with `make test`, `make lint`, `make typecheck`. See `make help` for everything.

## License
**Apache-2.0** (see [`LICENSE`](LICENSE) and ADR-001). Clean-room implementation — no proprietary Felt code or assets.
