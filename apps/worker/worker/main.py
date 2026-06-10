"""Worker entrypoint: start the health server, then run the Celery worker.

Run locally:  uv run python -m worker.main
"""

from . import ingest  # noqa: F401 — registers the ingest.dataset task
from .celery_app import celery_app
from .config import HEALTH_PORT
from .health import start_health_server


def main() -> None:
    start_health_server(HEALTH_PORT)
    celery_app.worker_main(argv=["worker", "--loglevel=INFO", "--concurrency=2"])


if __name__ == "__main__":
    main()
