# OpenFelt API image. Pinned to Python 3.12 (the host may run newer/older).
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/app/.venv/bin:$PATH"

# uv for fast, reproducible installs.
RUN pip install --no-cache-dir uv

WORKDIR /app

# Install deps first for layer caching.
COPY apps/api/pyproject.toml ./
COPY apps/api/.python-version ./
RUN uv sync --no-dev

# App source.
COPY apps/api/ ./

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
