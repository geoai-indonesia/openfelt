"""Shared response schemas."""

from typing import Any

from pydantic import BaseModel


class ErrorResponse(BaseModel):
    """The canonical error envelope (CLAUDE.md §8)."""

    error: str
    code: str
    detail: Any | None = None


# Reusable OpenAPI responses for documented failure modes.
AUTH_RESPONSES: dict[int | str, dict[str, Any]] = {
    401: {"model": ErrorResponse, "description": "Authentication required"},
    403: {"model": ErrorResponse, "description": "Forbidden"},
}
