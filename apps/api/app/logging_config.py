"""Structured (JSON) logging — the telemetry baseline the DoD asks for.

Every log line is one JSON object so it is greppable and ships cleanly to a log
aggregator. A request-id is attached per request by the middleware in main.py.
"""

import json
import logging
import sys
from datetime import UTC, datetime


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, object] = {
            "ts": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
        }
        # Promote any structured extras attached via logger.info(..., extra={...}).
        for key, value in getattr(record, "extra_fields", {}).items():
            payload[key] = value
        if record.exc_info:
            payload["exc"] = self.formatException(record.exc_info)
        return json.dumps(payload, default=str)


def configure_logging() -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(logging.INFO)


def log(logger: logging.Logger, level: int, msg: str, **fields: object) -> None:
    """Emit a structured log line with arbitrary key/value fields."""
    logger.log(level, msg, extra={"extra_fields": fields})
