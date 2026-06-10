"""Async job enqueue (Celery client). The API sends tasks by name over Redis;
the worker (apps/worker) owns the implementations, keeping the tiers decoupled."""

from celery import Celery

from .config import settings

_celery = Celery("openfelt-api", broker=settings.redis_url, backend=settings.redis_url)


def enqueue_ingest(dataset_id: object, map_id: object) -> None:
    _celery.send_task("ingest.dataset", args=[str(dataset_id), str(map_id)])
