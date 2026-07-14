import uuid
from datetime import datetime

from app.repositories.analytics_repository import AnalyticsEventRepository
from app.repositories.tryon_repository import TryonSessionRepository
from app.schemas.admin_report import FunnelReportOut, FunnelStep, OverviewReportOut, TimeseriesPoint, TimeseriesReportOut
from app.utils.enums import EventType

_FUNNEL_ORDER = [
    EventType.TRYON_STARTED,
    EventType.PRODUCT_VIEWED,
    EventType.ASSET_LOADED,
    EventType.ADD_TO_CART,
    EventType.PURCHASE_ATTRIBUTED,
]


class AdminReportService:
    def __init__(self, session):
        self.analytics_repo = AnalyticsEventRepository(session)
        self.tryon_repo = TryonSessionRepository(session)

    async def overview(self, tenant_id: uuid.UUID, date_from: datetime, date_to: datetime) -> OverviewReportOut:
        counts = await self.analytics_repo.count_by_type(tenant_id, date_from, date_to)
        unique_products = await self.analytics_repo.count_unique_products_viewed(tenant_id, date_from, date_to)
        total_sessions = await self.tryon_repo.count_started_in_range(tenant_id, date_from, date_to)

        return OverviewReportOut(
            date_from=date_from,
            date_to=date_to,
            total_tryon_sessions=total_sessions,
            event_counts_by_type=counts,
            unique_products_viewed=unique_products,
        )

    async def funnel(self, tenant_id: uuid.UUID, date_from: datetime, date_to: datetime) -> FunnelReportOut:
        counts = await self.analytics_repo.count_by_type(tenant_id, date_from, date_to)
        steps = [FunnelStep(event_type=et.value, count=counts.get(et.value, 0)) for et in _FUNNEL_ORDER]
        return FunnelReportOut(date_from=date_from, date_to=date_to, steps=steps)

    async def timeseries(self, tenant_id: uuid.UUID, date_from: datetime, date_to: datetime) -> TimeseriesReportOut:
        rows = await self.analytics_repo.timeseries_by_day(tenant_id, date_from, date_to)
        points = [
            TimeseriesPoint(day=day.date(), event_type=event_type.value, count=count)
            for day, event_type, count in rows
        ]
        return TimeseriesReportOut(date_from=date_from, date_to=date_to, points=points)
