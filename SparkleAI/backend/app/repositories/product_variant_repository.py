import uuid

from sqlalchemy import select

from app.models.product_variant import ProductVariant
from app.repositories.base_repository import BaseRepository


class ProductVariantRepository(BaseRepository[ProductVariant]):
    model = ProductVariant

    async def get_by_sku_suffix(
        self, tenant_id: uuid.UUID, product_id: uuid.UUID, sku_suffix: str
    ) -> ProductVariant | None:
        result = await self.session.execute(
            select(ProductVariant).where(
                ProductVariant.tenant_id == tenant_id,
                ProductVariant.product_id == product_id,
                ProductVariant.sku_suffix == sku_suffix,
            )
        )
        return result.scalar_one_or_none()

    async def list_for_product(
        self, tenant_id: uuid.UUID, product_id: uuid.UUID, offset: int, limit: int
    ) -> tuple[list[ProductVariant], int]:
        stmt = (
            select(ProductVariant)
            .where(ProductVariant.tenant_id == tenant_id, ProductVariant.product_id == product_id)
            .order_by(ProductVariant.created_at.desc())
        )
        return await self.paginate(stmt, offset, limit)
