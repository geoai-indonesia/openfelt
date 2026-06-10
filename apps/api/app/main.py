"""FastAPI application factory and middleware wiring.

Exposes OpenAPI at /openapi.json and Swagger UI at /docs (PRD §5.10). The
Starlette SessionMiddleware is present only to carry OAuth state for Authlib;
OpenFelt's own auth uses the DB-backed httpOnly session cookie.
"""

import logging
import time
import uuid

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware

from .config import settings
from .core.errors import register_error_handlers
from .logging_config import configure_logging, log
from .routers import auth, datasets, health, layers, maps, tiles

configure_logging()
logger = logging.getLogger("openfelt.api")

app = FastAPI(
    title="OpenFelt API",
    version="0.1.0",
    description=(
        "OpenFelt — open-source collaborative web mapping platform. "
        "Sprint 1: auth, organizations, and map CRUD. See docs/ for the full PRD."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.web_origin],
    allow_credentials=True,  # required so the SPA can send the session cookie
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.session_secret,
    same_site="lax",
    https_only=settings.cookie_secure,
)


@app.middleware("http")
async def request_logging(request: Request, call_next) -> Response:
    request_id = request.headers.get("x-request-id") or uuid.uuid4().hex
    start = time.perf_counter()
    response = await call_next(request)
    response.headers["x-request-id"] = request_id
    log(
        logger,
        logging.INFO,
        "request",
        method=request.method,
        path=request.url.path,
        status=response.status_code,
        duration_ms=round((time.perf_counter() - start) * 1000, 2),
        request_id=request_id,
    )
    return response


register_error_handlers(app)
app.include_router(health.router)
app.include_router(auth.router)
app.include_router(maps.router)
app.include_router(datasets.router)
app.include_router(layers.router)
app.include_router(tiles.router)


@app.get("/", tags=["meta"])
async def root() -> dict[str, str]:
    return {"name": "OpenFelt API", "version": app.version, "docs": "/docs"}
