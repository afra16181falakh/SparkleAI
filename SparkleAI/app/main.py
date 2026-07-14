import asyncio

from botocore.exceptions import BotoCoreError, ClientError
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.logging import configure_logging
from app.db.session import engine
from app.middleware.error_handler import register_exception_handlers
from app.middleware.request_id import RequestIDMiddleware
from app.storage.s3_client import get_s3_client

configure_logging()

app = FastAPI(
    title=settings.PROJECT_NAME,
    version="0.1.0",
    openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
    docs_url=f"{settings.API_V1_PREFIX}/docs",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RequestIDMiddleware)

register_exception_handlers(app)
app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.get("/health", tags=["health"])
async def health_liveness() -> dict:
    return {"status": "ok"}


def _check_bucket_reachable() -> bool:
    get_s3_client().head_bucket(Bucket=settings.S3_BUCKET_NAME)
    return True


async def _check_storage() -> str:
    """Best-effort, non-blocking: object storage being down should not flip
    /health/ready to unhealthy and start killing/restarting API pods over an
    upload-path dependency. Bounded to 2s so a hung endpoint can't stall the
    probe."""
    try:
        await asyncio.wait_for(asyncio.to_thread(_check_bucket_reachable), timeout=2.0)
        return "connected"
    except (BotoCoreError, ClientError, asyncio.TimeoutError, OSError):
        return "unreachable"


@app.get("/health/ready", tags=["health"])
async def health_readiness() -> dict:
    # Database connectivity is a hard requirement — let a failure here raise
    # and surface as a non-200, since nothing works without it.
    async with engine.connect() as conn:
        await conn.execute(text("SELECT 1"))

    storage_status = await _check_storage()

    return {"status": "ready", "database": "connected", "storage": storage_status}
