from datetime import datetime
from typing import Dict
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = Field(..., description="Application health status")
    app_name: str = Field(..., description="Application name")
    version: str = Field(..., description="Application version")
    environment: str = Field(..., description="Deployment environment")
    timestamp: datetime = Field(..., description="Current UTC timestamp")
    uptime_seconds: float = Field(..., description="Server uptime in seconds")
    python_version: str = Field(..., description="Python runtime version")
    system_info: Dict[str, str] = Field(default_factory=dict, description="Additional system metadata")

    model_config = {
        "json_schema_extra": {
            "example": {
                "status": "healthy",
                "app_name": "SparkleAI",
                "version": "1.0.0",
                "environment": "development",
                "timestamp": "2026-07-29T12:00:00Z",
                "uptime_seconds": 124.5,
                "python_version": "3.11.9",
                "system_info": {
                    "platform": "Windows-10",
                    "architecture": "AMD64"
                }
            }
        }
    }
