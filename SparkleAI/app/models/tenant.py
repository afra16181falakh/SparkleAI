from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, pg_enum
from app.db.mixins import TimestampMixin, UUIDPKMixin
from app.utils.enums import TenantStatus


class Tenant(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "tenants"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), nullable=False, unique=True, index=True)
    status: Mapped[TenantStatus] = mapped_column(
        pg_enum(TenantStatus, "tenant_status"),
        nullable=False,
        default=TenantStatus.TRIAL,
    )
    plan: Mapped[str] = mapped_column(String(50), nullable=False, default="free")

    brand_profile: Mapped["BrandProfile"] = relationship(
        back_populates="tenant", uselist=False, cascade="all, delete-orphan"
    )
