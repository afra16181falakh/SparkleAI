from datetime import datetime, timedelta, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.dependencies.db import DbSession
from app.dependencies.rbac import require_permission, require_tenant_scope
from app.dependencies.tenant import CurrentTenant
from app.schemas.admin_report import FunnelReportOut, OverviewReportOut, TimeseriesReportOut
from app.services.admin_report_service import AdminReportService
from app.utils.permissions import Permission

router = APIRouter(
    prefix="/admin/reports",
    tags=["admin-reporting"],
    dependencies=[Depends(require_tenant_scope), Depends(require_permission(Permission.ADMIN_REPORT_READ))],
)


def _default_range(date_from: datetime | None, date_to: datetime | None) -> tuple[datetime, datetime]:
    resolved_to = date_to or datetime.now(timezone.utc)
    resolved_from = date_from or (resolved_to - timedelta(days=30))
    return resolved_from, resolved_to


@router.get("/overview", response_model=OverviewReportOut)
async def get_overview(
    session: DbSession,
    tenant_context: CurrentTenant,
    date_from: Annotated[datetime | None, Query()] = None,
    date_to: Annotated[datetime | None, Query()] = None,
) -> OverviewReportOut:
    resolved_from, resolved_to = _default_range(date_from, date_to)
    return await AdminReportService(session).overview(tenant_context.tenant_id, resolved_from, resolved_to)


@router.get("/funnel", response_model=FunnelReportOut)
async def get_funnel(
    session: DbSession,
    tenant_context: CurrentTenant,
    date_from: Annotated[datetime | None, Query()] = None,
    date_to: Annotated[datetime | None, Query()] = None,
) -> FunnelReportOut:
    resolved_from, resolved_to = _default_range(date_from, date_to)
    return await AdminReportService(session).funnel(tenant_context.tenant_id, resolved_from, resolved_to)


@router.get("/timeseries", response_model=TimeseriesReportOut)
async def get_timeseries(
    session: DbSession,
    tenant_context: CurrentTenant,
    date_from: Annotated[datetime | None, Query()] = None,
    date_to: Annotated[datetime | None, Query()] = None,
) -> TimeseriesReportOut:
    resolved_from, resolved_to = _default_range(date_from, date_to)
    return await AdminReportService(session).timeseries(tenant_context.tenant_id, resolved_from, resolved_to)
