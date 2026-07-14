from fastapi import APIRouter

from app.dependencies.db import DbSession
from app.dependencies.tenant import PublicTenant
from app.schemas.analytics_event import AnalyticsEventBatchRequest, AnalyticsEventIngestRequest, AnalyticsEventOut
from app.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/analytics/events", tags=["analytics"])


@router.post("", response_model=AnalyticsEventOut)
async def ingest_event(
    payload: AnalyticsEventIngestRequest, session: DbSession, public_tenant: PublicTenant
) -> AnalyticsEventOut:
    """Public ingestion endpoint the frontend try-on engine calls directly.
    Idempotent via `idempotency_key` — safe to retry on a flaky connection
    without double-counting."""
    event = await AnalyticsService(session).ingest_event(public_tenant.tenant_id, payload)
    return AnalyticsEventOut.model_validate(event)


@router.post("/batch", response_model=list[AnalyticsEventOut])
async def ingest_batch(
    payload: AnalyticsEventBatchRequest, session: DbSession, public_tenant: PublicTenant
) -> list[AnalyticsEventOut]:
    """Batched ingestion so the frontend can flush a local event queue in
    one call instead of one HTTP round-trip per event."""
    events = await AnalyticsService(session).ingest_batch(public_tenant.tenant_id, payload.events)
    return [AnalyticsEventOut.model_validate(e) for e in events]
