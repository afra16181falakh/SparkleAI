import uuid
from datetime import datetime, timezone

from app.core.exceptions import ConflictError, NotFoundError
from app.models.product import Product
from app.repositories.product_repository import ProductRepository
from app.schemas.product import ProductCreate, ProductFilterParams, ProductUpdate
from app.services.audit_service import AuditService
from app.utils.enums import ActorType


class ProductService:
    def __init__(self, session):
        self.session = session
        self.repo = ProductRepository(session)
        self.audit = AuditService(session)

    async def create_product(self, tenant_id: uuid.UUID, payload: ProductCreate, actor_user_id: uuid.UUID) -> Product:
        if await self.repo.get_by_sku(tenant_id, payload.sku) is not None:
            raise ConflictError(f"SKU '{payload.sku}' already exists for this tenant")

        product = Product(tenant_id=tenant_id, **payload.model_dump())
        self.repo.add(product)
        await self.repo.flush()

        self.audit.record(
            tenant_id=tenant_id,
            actor_user_id=actor_user_id,
            actor_type=ActorType.USER,
            action="product.create",
            entity_type="product",
            entity_id=product.id,
            after_state={"sku": product.sku, "name": product.name},
        )
        return product

    async def get_product_or_404(self, tenant_id: uuid.UUID, product_id: uuid.UUID) -> Product:
        product = await self.repo.get_by_id(tenant_id, product_id)
        if product is None:
            raise NotFoundError(f"Product {product_id} not found")
        return product

    async def list_products(
        self, tenant_id: uuid.UUID, offset: int, limit: int, filters: ProductFilterParams
    ) -> tuple[list[Product], int]:
        return await self.repo.list_filtered(
            tenant_id,
            offset,
            limit,
            filters.category,
            filters.status,
            filters.search,
            filters.sort_by,
            filters.sort_dir,
        )

    async def update_product(
        self, tenant_id: uuid.UUID, product_id: uuid.UUID, payload: ProductUpdate, actor_user_id: uuid.UUID
    ) -> Product:
        product = await self.get_product_or_404(tenant_id, product_id)
        before = {"name": product.name, "status": product.status.value, "price": str(product.price)}
        updates = payload.model_dump(exclude_unset=True)
        for field, value in updates.items():
            setattr(product, field, value)
        await self.repo.flush()

        self.audit.record(
            tenant_id=tenant_id,
            actor_user_id=actor_user_id,
            actor_type=ActorType.USER,
            action="product.update",
            entity_type="product",
            entity_id=product.id,
            before_state=before,
            after_state={k: str(v) for k, v in updates.items()},
        )
        return product

    async def soft_delete_product(self, tenant_id: uuid.UUID, product_id: uuid.UUID, actor_user_id: uuid.UUID) -> None:
        product = await self.get_product_or_404(tenant_id, product_id)
        product.deleted_at = datetime.now(timezone.utc)
        await self.repo.flush()

        self.audit.record(
            tenant_id=tenant_id,
            actor_user_id=actor_user_id,
            actor_type=ActorType.USER,
            action="product.delete",
            entity_type="product",
            entity_id=product.id,
        )
