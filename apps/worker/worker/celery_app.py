"""Celery application (ADR-001: Celery + Redis).

Sprint 1 ships only a health task; ingest/tiling/analysis tasks are registered
here in later sprints (S3, S4, S10).
"""

from celery import Celery

from .config import REDIS_URL

celery_app = Celery("openfelt", broker=REDIS_URL, backend=REDIS_URL)
celery_app.conf.update(task_track_started=True, task_acks_late=True)


@celery_app.task(name="health.ping")
def ping() -> str:
    return "pong"
