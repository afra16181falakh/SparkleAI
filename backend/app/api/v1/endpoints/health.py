import platform
import sys
import time
from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.dependencies import get_current_settings
from app.core.constants import PROJECT_NAME, STATUS_HEALTHY, VERSION
from app.core.settings import Settings
from app.schemas.health import HealthResponse

router = APIRouter()

START_TIME = time.time()


@router.get("/health", response_model=HealthResponse, summary="Get application health status")
async def get_health(
    settings: Annotated[Settings, Depends(get_current_settings)]
) -> HealthResponse:
    current_time = time.time()
    uptime_seconds = round(current_time - START_TIME, 2)

    return HealthResponse(
        status=STATUS_HEALTHY,
        app_name=settings.APP_NAME or PROJECT_NAME,
        version=VERSION,
        environment=settings.APP_ENV,
        timestamp=datetime.now(timezone.utc),
        uptime_seconds=uptime_seconds,
        python_version=f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
        system_info={
            "os": platform.system(),
            "os_release": platform.release(),
            "architecture": platform.machine(),
            "python_implementation": platform.python_implementation(),
        },
    )
