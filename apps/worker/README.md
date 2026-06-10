# OpenFelt Worker

Celery worker (Celery + Redis, per ADR-001). Sprint 1 ships only a health
endpoint and a `health.ping` task scaffold; the GDAL/OGR ingest pipeline
(Sprint 3), tiling helpers (Sprint 4), and analysis ops (Sprint 10) register
their tasks here.

```bash
uv sync
uv run python -m worker.main     # celery worker + health server on :8001
```
