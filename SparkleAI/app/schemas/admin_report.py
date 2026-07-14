from datetime import date, datetime

from pydantic import BaseModel


class OverviewReportOut(BaseModel):
    date_from: datetime
    date_to: datetime
    total_tryon_sessions: int
    event_counts_by_type: dict[str, int]
    unique_products_viewed: int


class FunnelStep(BaseModel):
    event_type: str
    count: int


class FunnelReportOut(BaseModel):
    date_from: datetime
    date_to: datetime
    steps: list[FunnelStep]


class TimeseriesPoint(BaseModel):
    day: date
    event_type: str
    count: int


class TimeseriesReportOut(BaseModel):
    date_from: datetime
    date_to: datetime
    points: list[TimeseriesPoint]
