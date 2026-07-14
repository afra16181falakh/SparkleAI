import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Index, Integer, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, pg_enum
from app.db.mixins import TenantMixin, TimestampMixin, UUIDPKMixin
from app.utils.enums import AssetStatus, ProductCategory

if TYPE_CHECKING:
    from app.models.product import Product
    from app.models.product_variant import ProductVariant


class JewelleryAsset(UUIDPKMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "jewellery_assets"
    __table_args__ = (
        Index("ix_jewellery_assets_tenant_id_product_id", "tenant_id", "product_id"),
        Index("ix_jewellery_assets_tenant_id_status", "tenant_id", "status"),
    )

    product_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("products.id", ondelete="CASCADE"), nullable=True
    )
    variant_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("product_variants.id", ondelete="CASCADE"), nullable=True
    )
    category: Mapped[ProductCategory] = mapped_column(
        pg_enum(ProductCategory, "product_category"), nullable=False
    )

    glb_url: Mapped[str] = mapped_column(String(1024), nullable=False)
    glb_storage_key: Mapped[str] = mapped_column(String(1024), nullable=False)
    thumbnail_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    thumbnail_storage_key: Mapped[str | None] = mapped_column(String(1024), nullable=True)

    # e.g. ["gold", "diamond", "rose_gold_plated"]
    material_tags: Mapped[list[str]] = mapped_column(JSONB, nullable=False, default=list)
    # e.g. {"anchor_point": "earlobe", "offset": [0, -0.02, 0]}
    anchor_config: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    # e.g. {"unit": "mm", "width": 12.4, "height": 30.1}
    scale_metadata: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    # category-specific placement rules (e.g. ring finger index, bangle wrist diameter range)
    placement_metadata: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    # free-form brand-defined attributes (certification, care instructions, etc.)
    # folded in here instead of a separate EAV table — not clearly needed at MVP scale.
    custom_attributes: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)

    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    status: Mapped[AssetStatus] = mapped_column(
        pg_enum(AssetStatus, "asset_status"), nullable=False, default=AssetStatus.ACTIVE
    )

    product: Mapped["Product"] = relationship(back_populates="assets")
    variant: Mapped["ProductVariant"] = relationship(back_populates="assets")
