import uuid

from sqlalchemy import Select, asc, desc, or_, select

from app.models.product import Product
from app.repositories.base_repository import BaseRepository
from app.utils.enums import ProductCategory, ProductStatus


class ProductRepository(BaseRepository[Product]):
    model = Product

    def _base_stmt(self, tenant_id: uuid.UUID) -> Select:
        return select(Product).where(Product.tenant_id == tenant_id, Product.deleted_at.is_(None))

    async def get_by_id(self, tenant_id: uuid.UUID, id_: uuid.UUID) -> Product | None:
        stmt = self._base_stmt(tenant_id).where(Product.id == id_)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_sku(self, tenant_id: uuid.UUID, sku: str) -> Product | None:
        stmt = self._base_stmt(tenant_id).where(Product.sku == sku)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_filtered(
        self,
        tenant_id: uuid.UUID,
        offset: int,
        limit: int,
        category: ProductCategory | None,
        status: ProductStatus | None,
        search: str | None,
        sort_by: str,
        sort_dir: str,
    ) -> tuple[list[Product], int]:
        stmt = self._base_stmt(tenant_id)
        if category is not None:
            stmt = stmt.where(Product.category == category)
        if status is not None:
            stmt = stmt.where(Product.status == status)
        if search:
            like = f"%{search}%"
            stmt = stmt.where(or_(Product.name.ilike(like), Product.sku.ilike(like)))

        sort_column = getattr(Product, sort_by)
        stmt = stmt.order_by(asc(sort_column) if sort_dir == "asc" else desc(sort_column))

        return await self.paginate(stmt, offset, limit)
