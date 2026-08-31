"""
Common FastAPI dependency functions.
"""
import logging
from typing import Annotated

from fastapi import Depends, Request

from app.core.logging import get_logger
from app.core.settings import Settings, get_settings
from app.services.asset_service import AssetService, get_asset_service
from app.services.tryon_service import TryOnService, get_tryon_service


def get_current_settings(
    settings: Annotated[Settings, Depends(get_settings)]
) -> Settings:
    return settings


def get_request_id(request: Request) -> str:
    return getattr(request.state, "request_id", "unknown")


def get_request_logger(request: Request) -> logging.Logger:
    logger = get_logger("app.api")
    request_id = getattr(request.state, "request_id", None)
    if request_id:
        return logging.LoggerAdapter(logger, {"request_id": request_id})  # type: ignore
    return logger


def get_asset_service_dep() -> AssetService:
    return get_asset_service()


def get_tryon_service_dep() -> TryOnService:
    return get_tryon_service()


