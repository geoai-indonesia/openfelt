"""Liveness & readiness (PRD §8 observability; OF-S1-1 acceptance).

`/healthz` = process is up. `/readyz` = dependencies (DB) are reachable.
The worker exposes its own `/healthz` (see apps/worker).
"""

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from sqlalchemy import text

from ..db import DbSession

router = APIRouter(tags=["health"])


@router.get("/healthz")
async def healthz() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/readyz")
async def readyz(db: DbSession) -> JSONResponse:
    try:
        await db.execute(text("SELECT 1"))
    except Exception:  # noqa: BLE001 — readiness must never raise
        return JSONResponse(status_code=503, content={"status": "unavailable"})
    return JSONResponse(status_code=200, content={"status": "ready"})
