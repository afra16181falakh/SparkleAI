import uuid
from datetime import datetime

from pydantic import BaseModel

from app.utils.enums import SessionStatus


class TryonSessionStartRequest(BaseModel):
    product_id: uuid.UUID | None = None
    shopper_ref: str | None = None
    device_type: str | None = None
    browser: str | None = None
    os: str | None = None


class TryonSessionOut(BaseModel):
    id: uuid.UUID
    tenant_id: uuid.UUID
    session_token: str
    product_id: uuid.UUID | None
    device_type: str | None
    browser: str | None
    os: str | None
    status: SessionStatus
    started_at: datetime
    ended_at: datetime | None
    duration_seconds: int | None

    model_config = {"from_attributes": True}
