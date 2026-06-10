# OpenFelt worker image. GDAL/OGR system libs are added in Sprint 3 when the
# ingest pipeline needs them; Sprint 1 only needs Celery + Redis.
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/app/.venv/bin:$PATH"

RUN pip install --no-cache-dir uv

WORKDIR /app

COPY apps/worker/pyproject.toml ./
COPY apps/worker/.python-version ./
RUN uv sync --no-dev

COPY apps/worker/ ./

EXPOSE 8001
CMD ["python", "-m", "worker.main"]
