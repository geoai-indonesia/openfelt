"""Minimal worker config (12-factor). The heavy GDAL ingest pipeline lands in
Sprint 3; for now the worker only needs its broker and a health port."""

import os

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
HEALTH_PORT = int(os.getenv("HEALTH_PORT", "8001"))

SYNC_DATABASE_URL = os.getenv(
    "SYNC_DATABASE_URL", "postgresql+psycopg://openfelt:openfelt@localhost:5432/openfelt"
)

S3_ENDPOINT_URL = os.getenv("S3_ENDPOINT_URL", "http://localhost:9000")
S3_ACCESS_KEY = os.getenv("S3_ACCESS_KEY", "openfelt")
S3_SECRET_KEY = os.getenv("S3_SECRET_KEY", "openfelt-secret")
S3_BUCKET = os.getenv("S3_BUCKET", "openfelt-uploads")
