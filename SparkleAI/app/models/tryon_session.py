import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, Integer, String
from sqlalchemy.dialects.postgresql import INET, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, pg_enum
from app.db.mixins import TenantMixin, TimestampMixin, UUIDPKMixin
from app.utils.enums import SessionStatus


class TryonSession(UUIDPKMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "tryon_sessions"
    __table_args__ = (
        Index("ix_tryon_sessions_tenant_id_started_at", "tenant_id", "started_at"),
        Index("ix_tryon_sessions_tenant_id_product_id", "tenant_id", "product_id"),
    )

    session_token: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, index=True)
    # anonymous device/cookie identifier — no PII required for MVP
    shopper_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)
    product_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("products.id", ondelete="SET NULL"), nullable=True
    )
    device_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    browser: Mapped[str | None] = mapped_column(String(100), nullable=True)
    os: Mapped[str | None] = mapped_column(String(100), nullable=True)
    ip_address: Mapped[str | None] = mapped_column(INET, nullable=True)
    status: Mapped[SessionStatus] = mapped_column(
        pg_enum(SessionStatus, "session_status"), nullable=False, default=SessionStatus.ACTIVE
    )
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    duration_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)
