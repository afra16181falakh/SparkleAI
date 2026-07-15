import uuid

from app.core.exceptions import NotFoundError
from app.models.jewellery_asset import JewelleryAsset
from app.repositories.asset_repository import AssetRepository
from app.repositories.product_variant_repository import ProductVariantRepository
from app.schemas.jewellery_asset import JewelleryAssetCreate, JewelleryAssetUpdate
from app.services.audit_service import AuditService
from app.services.product_service import ProductService
from app.utils.enums import AssetStatus
from app.utils.enums import ActorType


class AssetService:
    def __init__(self, session):
        self.session = session
        self.repo = AssetRepository(session)
        self.variant_repo = ProductVariantRepository(session)
        self.product_service = ProductService(session)
        self.audit = AuditService(session)

    async def _validate_ownership(
        self, tenant_id: uuid.UUID, product_id: uuid.UUID | None, variant_id: uuid.UUID | None
    ) -> None:
        if product_id is not None:
            await self.product_service.get_product_or_404(tenant_id, product_id)
        if variant_id is not None:
            variant = await self.variant_repo.get_by_id(tenant_id, variant_id)
            if variant is None:
                raise NotFoundError(f"Product variant {variant_id} not found")

    async def create_asset(
        self, tenant_id: uuid.UUID, payload: JewelleryAssetCreate, actor_user_id: uuid.UUID
    ) -> JewelleryAsset:
        await self._validate_ownership(tenant_id, payload.product_id, payload.variant_id)

        asset = JewelleryAsset(
            tenant_id=tenant_id,
            product_id=payload.product_id,
            variant_id=payload.variant_id,
            category=payload.category,
            glb_url="",
            glb_storage_key="",
            material_tags=payload.material_tags,
            anchor_config=payload.anchor_config,
            scale_metadata=payload.scale_metadata,
            placement_metadata=payload.placement_metadata,
            custom_attributes=payload.custom_attributes,
            status=AssetStatus.INACTIVE,  # becomes ACTIVE once a GLB is actually uploaded/confirmed
        )
        self.repo.add(asset)
        await self.repo.flush()

        self.audit.record(
            tenant_id=tenant_id,
            actor_user_id=actor_user_id,
            actor_type=ActorType.USER,
            action="asset.create",
            entity_type="jewellery_asset",
            entity_id=asset.id,
            after_state={"category": asset.category.value, "product_id": str(payload.product_id)},
        )
        return asset

    async def get_asset_or_404(self, tenant_id: uuid.UUID, asset_id: uuid.UUID) -> JewelleryAsset:
        asset = await self.repo.get_by_id(tenant_id, asset_id)
        if asset is None:
            raise NotFoundError(f"Asset {asset_id} not found")
        return asset

    async def list_assets(
        self, tenant_id: uuid.UUID, offset: int, limit: int, status: AssetStatus | None
    ) -> tuple[list[JewelleryAsset], int]:
        return await self.repo.list_filtered(tenant_id, offset, limit, status)

    async def list_assets_for_product(
        self, tenant_id: uuid.UUID, product_id: uuid.UUID, offset: int, limit: int, active_only: bool = False
    ) -> tuple[list[JewelleryAsset], int]:
        await self.product_service.get_product_or_404(tenant_id, product_id)
        return await self.repo.list_for_product(tenant_id, product_id, offset, limit, active_only)

    async def update_asset(
        self, tenant_id: uuid.UUID, asset_id: uuid.UUID, payload: JewelleryAssetUpdate, actor_user_id: uuid.UUID
    ) -> JewelleryAsset:
        asset = await self.get_asset_or_404(tenant_id, asset_id)
        updates = payload.model_dump(exclude_unset=True)
        for field, value in updates.items():
            setattr(asset, field, value)
        await self.repo.flush()

        self.audit.record(
            tenant_id=tenant_id,
            actor_user_id=actor_user_id,
            actor_type=ActorType.USER,
            action="asset.update",
            entity_type="jewellery_asset",
            entity_id=asset.id,
            after_state={k: (v.value if hasattr(v, "value") else v) for k, v in updates.items()},
        )
        return asset
