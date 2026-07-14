import uuid

from sqlalchemy import select

from app.models.jewellery_asset import JewelleryAsset
from app.repositories.base_repository import BaseRepository
from app.utils.enums import AssetStatus


class AssetRepository(BaseRepository[JewelleryAsset]):
    model = JewelleryAsset

    async def list_for_product(
        self, tenant_id: uuid.UUID, product_id: uuid.UUID, offset: int, limit: int, active_only: bool = False
    ) -> tuple[list[JewelleryAsset], int]:
        stmt = select(JewelleryAsset).where(
            JewelleryAsset.tenant_id == tenant_id, JewelleryAsset.product_id == product_id
        )
        if active_only:
            stmt = stmt.where(JewelleryAsset.status == AssetStatus.ACTIVE)
        stmt = stmt.order_by(JewelleryAsset.created_at.desc())
        return await self.paginate(stmt, offset, limit)

    async def list_filtered(
        self, tenant_id: uuid.UUID, offset: int, limit: int, status: AssetStatus | None
    ) -> tuple[list[JewelleryAsset], int]:
        stmt = select(JewelleryAsset).where(JewelleryAsset.tenant_id == tenant_id)
        if status is not None:
            stmt = stmt.where(JewelleryAsset.status == status)
        stmt = stmt.order_by(JewelleryAsset.created_at.desc())
        return await self.paginate(stmt, offset, limit)
