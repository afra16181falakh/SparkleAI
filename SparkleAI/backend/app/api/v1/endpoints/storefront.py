import uuid
from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.exceptions import NotFoundError
from app.dependencies.db import DbSession
from app.dependencies.tenant import PublicTenant
from app.schemas.common import ListResponse, PaginationParams
from app.schemas.jewellery_asset import JewelleryAssetOut
from app.schemas.product import ProductFilterParams, ProductOut
from app.services.asset_service import AssetService
from app.services.product_service import ProductService
from app.utils.enums import ProductStatus

router = APIRouter(prefix="/storefront", tags=["storefront"])


@router.get("/products", response_model=ListResponse[ProductOut])
async def list_storefront_products(
    session: DbSession,
    public_tenant: PublicTenant,
    pagination: Annotated[PaginationParams, Depends()],
    filters: Annotated[ProductFilterParams, Depends()],
) -> ListResponse[ProductOut]:
    """Shoppers only ever see published products, regardless of what the
    query params ask for."""
    filters.status = ProductStatus.ACTIVE
    products, total = await ProductService(session).list_products(
        public_tenant.tenant_id, pagination.offset, pagination.limit, filters
    )
    return ListResponse(
        items=[ProductOut.model_validate(p) for p in products],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
    )


@router.get("/products/{product_id}", response_model=ProductOut)
async def get_storefront_product(product_id: uuid.UUID, session: DbSession, public_tenant: PublicTenant) -> ProductOut:
    product = await ProductService(session).get_product_or_404(public_tenant.tenant_id, product_id)
    if product.status != ProductStatus.ACTIVE:
        raise NotFoundError(f"Product {product_id} not found")
    return ProductOut.model_validate(product)


@router.get("/products/{product_id}/assets", response_model=ListResponse[JewelleryAssetOut])
async def list_storefront_product_assets(
    product_id: uuid.UUID,
    session: DbSession,
    public_tenant: PublicTenant,
    pagination: Annotated[PaginationParams, Depends()],
) -> ListResponse[JewelleryAssetOut]:
    """The frontend try-on engine calls this to fetch GLB URLs + placement
    metadata for a product. Only ACTIVE assets are ever returned here."""
    assets, total = await AssetService(session).list_assets_for_product(
        public_tenant.tenant_id, product_id, pagination.offset, pagination.limit, active_only=True
    )
    return ListResponse(
        items=[JewelleryAssetOut.model_validate(a) for a in assets],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
    )
