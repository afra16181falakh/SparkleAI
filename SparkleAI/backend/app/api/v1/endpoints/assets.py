import uuid
from typing import Annotated

from fastapi import APIRouter, Depends

from app.dependencies.db import DbSession
from app.dependencies.rbac import require_permission, require_tenant_scope
from app.dependencies.tenant import CurrentTenant
from app.schemas.common import ListResponse, PaginationParams
from app.schemas.jewellery_asset import JewelleryAssetCreate, JewelleryAssetOut, JewelleryAssetUpdate
from app.services.asset_service import AssetService
from app.utils.enums import AssetStatus
from app.utils.permissions import Permission

router = APIRouter(prefix="/assets", tags=["assets"], dependencies=[Depends(require_tenant_scope)])


@router.post("", response_model=JewelleryAssetOut, dependencies=[Depends(require_permission(Permission.ASSET_WRITE))])
async def create_asset(payload: JewelleryAssetCreate, session: DbSession, tenant_context: CurrentTenant) -> JewelleryAssetOut:
    asset = await AssetService(session).create_asset(tenant_context.tenant_id, payload, tenant_context.user_id)
    return JewelleryAssetOut.model_validate(asset)


@router.get("", response_model=ListResponse[JewelleryAssetOut], dependencies=[Depends(require_permission(Permission.ASSET_READ))])
async def list_assets(
    session: DbSession,
    tenant_context: CurrentTenant,
    pagination: Annotated[PaginationParams, Depends()],
    status: AssetStatus | None = None,
) -> ListResponse[JewelleryAssetOut]:
    assets, total = await AssetService(session).list_assets(
        tenant_context.tenant_id, pagination.offset, pagination.limit, status
    )
    return ListResponse(
        items=[JewelleryAssetOut.model_validate(a) for a in assets],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
    )


@router.get("/{asset_id}", response_model=JewelleryAssetOut, dependencies=[Depends(require_permission(Permission.ASSET_READ))])
async def get_asset(asset_id: uuid.UUID, session: DbSession, tenant_context: CurrentTenant) -> JewelleryAssetOut:
    asset = await AssetService(session).get_asset_or_404(tenant_context.tenant_id, asset_id)
    return JewelleryAssetOut.model_validate(asset)


@router.patch("/{asset_id}", response_model=JewelleryAssetOut, dependencies=[Depends(require_permission(Permission.ASSET_WRITE))])
async def update_asset(
    asset_id: uuid.UUID, payload: JewelleryAssetUpdate, session: DbSession, tenant_context: CurrentTenant
) -> JewelleryAssetOut:
    asset = await AssetService(session).update_asset(tenant_context.tenant_id, asset_id, payload, tenant_context.user_id)
    return JewelleryAssetOut.model_validate(asset)
