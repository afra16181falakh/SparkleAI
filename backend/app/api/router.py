from fastapi import APIRouter
from app.api.v1.router import api_v1_router
from app.core.settings import get_settings

settings = get_settings()
root_router = APIRouter()

root_router.include_router(api_v1_router, prefix=settings.API_V1_STR)
