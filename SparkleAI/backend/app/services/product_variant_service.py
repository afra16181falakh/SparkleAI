import uuid

from app.core.exceptions import ConflictError, NotFoundError
from app.models.product_variant import ProductVariant
from app.repositories.product_variant_repository import ProductVariantRepository
from app.schemas.product_variant import ProductVariantCreate, ProductVariantUpdate
from app.services.audit_service import AuditService
from app.services.product_service import ProductService
from app.utils.enums import ActorType


class ProductVariantService:
    def __init__(self, session):
        self.session = session
        self.repo = ProductVariantRepository(session)
        self.product_service = ProductService(session)
        self.audit = AuditService(session)

    async def create_variant(
        self, tenant_id: uuid.UUID, product_id: uuid.UUID, payload: ProductVariantCreate, actor_user_id: uuid.UUID
    ) -> ProductVariant:
        # Confirms the product both exists and belongs to this tenant before
        # a variant can be attached to it — closes the IDOR path where a
        # caller guesses another tenant's product_id.
        await self.product_service.get_product_or_404(tenant_id, product_id)

        if await self.repo.get_by_sku_suffix(tenant_id, product_id, payload.sku_suffix) is not None:
            raise ConflictError(f"Variant sku_suffix '{payload.sku_suffix}' already exists for this product")

        variant = ProductVariant(tenant_id=tenant_id, product_id=product_id, **payload.model_dump())
        self.repo.add(variant)
        await self.repo.flush()

        self.audit.record(
            tenant_id=tenant_id,
            actor_user_id=actor_user_id,
            actor_type=ActorType.USER,
            action="product_variant.create",
            entity_type="product_variant",
            entity_id=variant.id,
            after_state={"name": variant.name, "sku_suffix": variant.sku_suffix},
        )
        return variant

    async def get_variant_or_404(self, tenant_id: uuid.UUID, variant_id: uuid.UUID) -> ProductVariant:
        variant = await self.repo.get_by_id(tenant_id, variant_id)
        if variant is None:
            raise NotFoundError(f"Product variant {variant_id} not found")
        return variant

    async def list_variants(
        self, tenant_id: uuid.UUID, product_id: uuid.UUID, offset: int, limit: int
    ) -> tuple[list[ProductVariant], int]:
        await self.product_service.get_product_or_404(tenant_id, product_id)
        return await self.repo.list_for_product(tenant_id, product_id, offset, limit)

    async def update_variant(
        self, tenant_id: uuid.UUID, variant_id: uuid.UUID, payload: ProductVariantUpdate, actor_user_id: uuid.UUID
    ) -> ProductVariant:
        variant = await self.get_variant_or_404(tenant_id, variant_id)
        updates = payload.model_dump(exclude_unset=True)
        for field, value in updates.items():
            setattr(variant, field, value)
        await self.repo.flush()

        self.audit.record(
            tenant_id=tenant_id,
            actor_user_id=actor_user_id,
            actor_type=ActorType.USER,
            action="product_variant.update",
            entity_type="product_variant",
            entity_id=variant.id,
            after_state={k: str(v) for k, v in updates.items()},
        )
        return variant

    async def delete_variant(self, tenant_id: uuid.UUID, variant_id: uuid.UUID, actor_user_id: uuid.UUID) -> None:
        variant = await self.get_variant_or_404(tenant_id, variant_id)
        await self.repo.delete(variant)
        await self.repo.flush()

        self.audit.record(
            tenant_id=tenant_id,
            actor_user_id=actor_user_id,
            actor_type=ActorType.USER,
            action="product_variant.delete",
            entity_type="product_variant",
            entity_id=variant_id,
        )
