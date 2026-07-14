import uuid
from datetime import datetime

from sqlalchemy import func, select, text
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.models.analytics_event import AnalyticsEvent
from app.utils.enums import EventType

# Matches the partial unique index defined in the jewellery_assets migration:
# uq_analytics_events_tenant_id_idempotency_key ON (tenant_id, idempotency_key)
# WHERE idempotency_key IS NOT NULL.
_IDEMPOTENCY_INDEX_ELEMENTS = ["tenant_id", "idempotency_key"]
_IDEMPOTENCY_INDEX_WHERE = text("idempotency_key IS NOT NULL")


class AnalyticsEventRepository:
    def __init__(self, session):
        self.session = session

    async def create_idempotent(
        self,
        tenant_id: uuid.UUID,
        session_id: uuid.UUID | None,
        event_type: EventType,
        product_id: uuid.UUID | None,
        asset_id: uuid.UUID | None,
        payload: dict,
        idempotency_key: str | None,
        occurred_at: datetime,
    ) -> AnalyticsEvent:
        new_id = uuid.uuid4()
        stmt = pg_insert(AnalyticsEvent).values(
            id=new_id,
            tenant_id=tenant_id,
            session_id=session_id,
            event_type=event_type,
            product_id=product_id,
            asset_id=asset_id,
            payload=payload,
            idempotency_key=idempotency_key,
            occurred_at=occurred_at,
        )
        if idempotency_key is not None:
            stmt = stmt.on_conflict_do_nothing(
                index_elements=_IDEMPOTENCY_INDEX_ELEMENTS,
                index_where=_IDEMPOTENCY_INDEX_WHERE,
            )
        stmt = stmt.returning(AnalyticsEvent)

        result = await self.session.execute(stmt)
        row = result.scalars().one_or_none()
        if row is not None:
            return row

        # idempotency_key collided with an existing row for this tenant —
        # return the original event instead of erroring on the retry.
        existing = await self.session.execute(
            select(AnalyticsEvent).where(
                AnalyticsEvent.tenant_id == tenant_id,
                AnalyticsEvent.idempotency_key == idempotency_key,
            )
        )
        return existing.scalar_one()

    async def count_by_type(
        self, tenant_id: uuid.UUID, date_from: datetime, date_to: datetime
    ) -> dict[str, int]:
        stmt = (
            select(AnalyticsEvent.event_type, func.count())
            .where(
                AnalyticsEvent.tenant_id == tenant_id,
                AnalyticsEvent.occurred_at >= date_from,
                AnalyticsEvent.occurred_at <= date_to,
            )
            .group_by(AnalyticsEvent.event_type)
        )
        result = await self.session.execute(stmt)
        return {event_type.value: count for event_type, count in result.all()}

    async def count_unique_products_viewed(
        self, tenant_id: uuid.UUID, date_from: datetime, date_to: datetime
    ) -> int:
        stmt = select(func.count(func.distinct(AnalyticsEvent.product_id))).where(
            AnalyticsEvent.tenant_id == tenant_id,
            AnalyticsEvent.event_type == EventType.PRODUCT_VIEWED,
            AnalyticsEvent.occurred_at >= date_from,
            AnalyticsEvent.occurred_at <= date_to,
            AnalyticsEvent.product_id.is_not(None),
        )
        return await self.session.scalar(stmt) or 0

    async def timeseries_by_day(
        self, tenant_id: uuid.UUID, date_from: datetime, date_to: datetime
    ) -> list[tuple]:
        day_col = func.date_trunc("day", AnalyticsEvent.occurred_at)
        stmt = (
            select(day_col.label("day"), AnalyticsEvent.event_type, func.count())
            .where(
                AnalyticsEvent.tenant_id == tenant_id,
                AnalyticsEvent.occurred_at >= date_from,
                AnalyticsEvent.occurred_at <= date_to,
            )
            .group_by(day_col, AnalyticsEvent.event_type)
            .order_by(day_col)
        )
        result = await self.session.execute(stmt)
        return result.all()
