from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Index, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, pg_enum
from app.db.mixins import TenantMixin, TimestampMixin, UUIDPKMixin
from app.utils.enums import ProductCategory, ProductStatus

if TYPE_CHECKING:
    from app.models.jewellery_asset import JewelleryAsset
    from app.models.product_variant import ProductVariant


class Product(UUIDPKMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "products"
    __table_args__ = (
        UniqueConstraint("tenant_id", "sku", name="uq_products_tenant_id_sku"),
        Index("ix_products_tenant_id_category", "tenant_id", "category"),
        Index("ix_products_tenant_id_status", "tenant_id", "status"),
    )

    sku: Mapped[str] = mapped_column(String(100), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(String(4000), nullable=True)
    category: Mapped[ProductCategory] = mapped_column(
        pg_enum(ProductCategory, "product_category"), nullable=False
    )
    price: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD")
    status: Mapped[ProductStatus] = mapped_column(
        pg_enum(ProductStatus, "product_status"), nullable=False, default=ProductStatus.DRAFT
    )
    thumbnail_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    variants: Mapped[list["ProductVariant"]] = relationship(
        back_populates="product", cascade="all, delete-orphan"
    )
    assets: Mapped[list["JewelleryAsset"]] = relationship(
        back_populates="product", cascade="all, delete-orphan"
    )
