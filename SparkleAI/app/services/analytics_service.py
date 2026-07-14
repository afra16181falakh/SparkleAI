import uuid

from sqlalchemy.exc import IntegrityError

from app.core.exceptions import UnprocessableEntityError
from app.models.analytics_event import AnalyticsEvent
from app.repositories.analytics_repository import AnalyticsEventRepository
from app.schemas.analytics_event import AnalyticsEventIngestRequest


class AnalyticsService:
    def __init__(self, session):
        self.session = session
        self.repo = AnalyticsEventRepository(session)

    async def ingest_event(self, tenant_id: uuid.UUID, payload: AnalyticsEventIngestRequest) -> AnalyticsEvent:
        # A SAVEPOINT (not a full rollback) so one bad reference in a batch
        # can't wipe out other events already flushed earlier in the same
        # request's transaction.
        try:
            async with self.session.begin_nested():
                event = await self.repo.create_idempotent(
                    tenant_id=tenant_id,
                    session_id=payload.session_id,
                    event_type=payload.event_type,
                    product_id=payload.product_id,
                    asset_id=payload.asset_id,
                    payload=payload.payload,
                    idempotency_key=payload.idempotency_key,
                    occurred_at=payload.occurred_at,
                )
        except IntegrityError as exc:
            raise UnprocessableEntityError(
                "session_id/product_id/asset_id must reference existing records for this tenant"
            ) from exc
        return event

    async def ingest_batch(
        self, tenant_id: uuid.UUID, events: list[AnalyticsEventIngestRequest]
    ) -> list[AnalyticsEvent]:
        return [await self.ingest_event(tenant_id, event) for event in events]
