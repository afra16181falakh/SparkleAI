import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, String, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, pg_enum
from app.db.mixins import TenantMixin, UUIDPKMixin
from app.utils.enums import EventType


class AnalyticsEvent(UUIDPKMixin, TenantMixin, Base):
    """Append-only event log. No updated_at — events are immutable once written.

    Indexing here is deliberately narrow: composite btree indexes cover the
    dashboard/funnel query shapes (by type+time, by session, by product+time).
    The JSONB `payload` column is not indexed at MVP scale — add a targeted
    GIN/expression index later only if a specific key is queried directly.

    Future scale note: this is the one table expected to grow unbounded.
    Plan is to convert to a native Postgres RANGE (occurred_at) partitioned
    table (monthly) once volume passes ~10-50M rows — transparent to the
    application layer since the table name and columns don't change.
    """

    __tablename__ = "analytics_events"
    __table_args__ = (
        Index("ix_analytics_events_tenant_id_type_occurred_at", "tenant_id", "event_type", "occurred_at"),
        Index("ix_analytics_events_tenant_id_session_id", "tenant_id", "session_id"),
        Index("ix_analytics_events_tenant_id_product_id_occurred_at", "tenant_id", "product_id", "occurred_at"),
        Index(
            "uq_analytics_events_tenant_id_idempotency_key",
            "tenant_id",
            "idempotency_key",
            unique=True,
            postgresql_where="idempotency_key IS NOT NULL",
        ),
    )

    session_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tryon_sessions.id", ondelete="SET NULL"), nullable=True
    )
    event_type: Mapped[EventType] = mapped_column(pg_enum(EventType, "event_type"), nullable=False)
    product_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("products.id", ondelete="SET NULL"), nullable=True
    )
    asset_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("jewellery_assets.id", ondelete="SET NULL"), nullable=True
    )
    # event-specific structured data: dwell seconds, cart value, device metadata, etc.
    payload: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    # client-supplied dedup key for safe retries on flaky mobile networks
    idempotency_key: Mapped[str | None] = mapped_column(String(100), nullable=True)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
