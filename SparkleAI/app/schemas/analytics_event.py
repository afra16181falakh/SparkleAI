import uuid
from datetime import datetime

from pydantic import BaseModel, Field

from app.utils.enums import EventType


class AnalyticsEventIngestRequest(BaseModel):
    session_id: uuid.UUID | None = None
    event_type: EventType
    product_id: uuid.UUID | None = None
    asset_id: uuid.UUID | None = None
    payload: dict = Field(default_factory=dict)
    idempotency_key: str | None = Field(default=None, max_length=100)
    occurred_at: datetime


class AnalyticsEventBatchRequest(BaseModel):
    events: list[AnalyticsEventIngestRequest] = Field(min_length=1, max_length=200)


class AnalyticsEventOut(BaseModel):
    id: uuid.UUID
    tenant_id: uuid.UUID
    session_id: uuid.UUID | None
    event_type: EventType
    product_id: uuid.UUID | None
    asset_id: uuid.UUID | None
    payload: dict
    occurred_at: datetime

    model_config = {"from_attributes": True}
