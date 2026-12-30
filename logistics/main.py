from __future__ import annotations

import logging
import re
import sys
import time
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from .api import router
from .database import initialize, read_connection

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("logistics.http")
REQUEST_ID_PATTERN = re.compile(r"[A-Za-z0-9._:-]{1,80}")
WEB_ROOT_CANDIDATES = (
    Path(__file__).resolve().parent.parent / "web",
    Path(sys.prefix) / "web",
)
WEB_ROOT = next(
    (candidate for candidate in WEB_ROOT_CANDIDATES if (candidate / "index.html").is_file()), WEB_ROOT_CANDIDATES[0]
)


def is_valid_request_id(supplied: str) -> bool:
    """Accept only bounded, printable request IDs safe for response headers and logs."""
    return bool(REQUEST_ID_PATTERN.fullmatch(supplied))


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Initialize the local schema and deterministic demonstration dataset."""
    initialize()
    logger.info("logistics database initialized; synthetic demo mode is active")
    yield
    logger.info("logistics API stopped")


app = FastAPI(
    title="Logistics Supply Chain Platform",
    summary="Local operations, inventory, shipment, cold-chain, and billing simulator",
    version="1.0.0",
    openapi_url="/api/openapi.json",
    docs_url="/api/docs",
    redoc_url=None,
    lifespan=lifespan,
)
app.include_router(router)
app.mount("/static", StaticFiles(directory=WEB_ROOT), name="static")


@app.middleware("http")
async def request_observability(request: Request, call_next):
    """Attach request context, response security headers, and a duration log entry."""
    supplied = request.headers.get("x-request-id", "")
    request_id = supplied if is_valid_request_id(supplied) else uuid.uuid4().hex
    request.state.request_id = request_id
    started = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        elapsed_ms = (time.perf_counter() - started) * 1000
        logger.exception(
            "request_id=%s method=%s path=%s duration_ms=%.2f uncaught=true",
            request_id,
            request.method,
            request.url.path,
            elapsed_ms,
        )
        raise
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "same-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["Cross-Origin-Opener-Policy"] = "same-origin"
    if request.url.path != "/api/docs":
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; base-uri 'self'; connect-src 'self'; font-src 'self'; "
            "frame-ancestors 'none'; img-src 'self' data:; object-src 'none'; "
            "script-src 'self'; style-src 'self'"
        )
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    elapsed_ms = (time.perf_counter() - started) * 1000
    logger.info(
        "request_id=%s method=%s path=%s status=%s duration_ms=%.2f",
        request_id,
        request.method,
        request.url.path,
        response.status_code,
        elapsed_ms,
    )
    return response


@app.exception_handler(Exception)
async def unexpected_error(request: Request, error: Exception) -> JSONResponse:
    """Return a sanitized internal failure while preserving its correlation ID."""
    request_id = getattr(request.state, "request_id", uuid.uuid4().hex)
    logger.exception("request_id=%s unhandled_error=%s", request_id, type(error).__name__)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "request_id": request_id},
        headers={"X-Request-ID": request_id, "Cache-Control": "no-store"},
    )


@app.get("/", include_in_schema=False)
def dashboard_page() -> FileResponse:
    """Serve the accessible single-page dashboard from the local static bundle."""
    return FileResponse(WEB_ROOT / "index.html", media_type="text/html")


@app.get("/ready", include_in_schema=False)
@app.get("/api/ready", include_in_schema=False)
def readiness() -> dict[str, str]:
    """Verify SQLite is readable for orchestrators without exposing local paths."""
    connection = None
    try:
        connection = read_connection()
        connection.execute("SELECT 1").fetchone()
        return {"status": "ready", "database": "sqlite"}
    except Exception as error:
        logger.warning("readiness database probe failed: %s", type(error).__name__)
        raise HTTPException(status_code=503, detail="Local persistence is unavailable") from error
    finally:
        if connection is not None:
            connection.close()
