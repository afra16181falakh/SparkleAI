from contextlib import asynccontextmanager
from typing import AsyncGenerator

from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.router import root_router
from app.api.v1.endpoints import health
from app.core.constants import PROJECT_NAME, VERSION
from app.core.logging import get_logger, setup_logging
from app.core.settings import get_settings
from app.services import get_asset_service, get_tryon_repository_service
from app.utils.middleware import RequestIDMiddleware, register_exception_handlers

# Initialize Logging
setup_logging()
logger = get_logger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    # Startup hook
    logger.info(f"Starting {settings.APP_NAME} backend v{VERSION} in [{settings.APP_ENV}] environment...")
    logger.info(f"API v1 prefix configured at: {settings.API_V1_STR}")
    logger.info(f"Configured TRYON_MODE: [{settings.TRYON_MODE}]")
    
    # Initialize & Scan Asset Catalog on Startup
    asset_service = get_asset_service()
    asset_service.scan_assets()

    # Pre-load & Validate Try-On Repository manifest
    repo_service = get_tryon_repository_service()
    repo_service.load_repository()
    
    yield
    # Shutdown hook
    logger.info(f"Shutting down {settings.APP_NAME} backend gracefully...")


app = FastAPI(
    title=settings.APP_NAME or PROJECT_NAME,
    version=VERSION,
    debug=settings.DEBUG,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# CORS Middleware Setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom Request ID Middleware
app.add_middleware(RequestIDMiddleware)

# Register Exception Handlers
register_exception_handlers(app)

# Mount Static Assets Directory if it exists
assets_path = Path(settings.ASSETS_DIR)
if assets_path.exists():
    app.mount(settings.ASSETS_BASE_URL, StaticFiles(directory=assets_path), name="assets")

uploads_path = Path("uploads")
if uploads_path.exists():
    app.mount("/uploads", StaticFiles(directory=uploads_path), name="uploads")

# Mount API Routers
app.include_router(root_router)

# Top-level Health check endpoint alias for convenience
app.include_router(health.router, tags=["Health"])


@app.get("/", include_in_schema=False)
async def root():
    return {
        "name": settings.APP_NAME,
        "version": VERSION,
        "environment": settings.APP_ENV,
        "docs": "/docs",
        "health": "/health",
    }
