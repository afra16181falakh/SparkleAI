import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import CITEXT, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.mixins import TimestampMixin, UUIDPKMixin

if TYPE_CHECKING:
    from app.models.rbac import UserRole


class User(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "users"
    __table_args__ = (
        # Regular users: unique email per tenant.
        UniqueConstraint("tenant_id", "email", name="uq_users_tenant_id_email"),
        # Platform superusers (tenant_id IS NULL): email must be globally unique.
        Index(
            "uq_users_global_email_when_no_tenant",
            "email",
            unique=True,
            postgresql_where="tenant_id IS NULL",
        ),
    )

    # Nullable only for platform-level superusers with no brand affiliation.
    tenant_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=True, index=True
    )
    # CITEXT gives case-insensitive equality/uniqueness at the DB level so
    # "User@x.com" and "user@x.com" collide correctly without app-layer
    # normalization being the only line of defense.
    email: Mapped[str] = mapped_column(CITEXT, nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    is_superuser: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    user_roles: Mapped[list["UserRole"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
