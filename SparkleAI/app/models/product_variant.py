import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Numeric, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, pg_enum
from app.db.mixins import TenantMixin, TimestampMixin, UUIDPKMixin
from app.utils.enums import ProductStatus

if TYPE_CHECKING:
    from app.models.jewellery_asset import JewelleryAsset
    from app.models.product import Product


class ProductVariant(UUIDPKMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "product_variants"
    __table_args__ = (
        UniqueConstraint("product_id", "sku_suffix", name="uq_product_variants_product_id_sku_suffix"),
    )

    product_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    sku_suffix: Mapped[str] = mapped_column(String(50), nullable=False)
    # e.g. {"size": "18in", "metal_color": "rose_gold", "gem": "diamond"}
    attributes: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    price_override: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)
    currency: Mapped[str | None] = mapped_column(String(3), nullable=True)
    status: Mapped[ProductStatus] = mapped_column(
        pg_enum(ProductStatus, "product_status"), nullable=False, default=ProductStatus.DRAFT
    )

    product: Mapped["Product"] = relationship(back_populates="variants")
    assets: Mapped[list["JewelleryAsset"]] = relationship(
        back_populates="variant", cascade="all, delete-orphan"
    )
