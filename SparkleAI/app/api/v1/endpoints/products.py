import uuid
from typing import Annotated

from fastapi import APIRouter, Depends

from app.dependencies.db import DbSession
from app.dependencies.rbac import require_permission, require_tenant_scope
from app.dependencies.tenant import CurrentTenant
from app.schemas.common import ListResponse, PaginationParams
from app.schemas.product import ProductCreate, ProductFilterParams, ProductOut, ProductUpdate
from app.services.product_service import ProductService
from app.utils.permissions import Permission

router = APIRouter(prefix="/products", tags=["products"], dependencies=[Depends(require_tenant_scope)])


@router.post("", response_model=ProductOut, dependencies=[Depends(require_permission(Permission.PRODUCT_WRITE))])
async def create_product(payload: ProductCreate, session: DbSession, tenant_context: CurrentTenant) -> ProductOut:
    product = await ProductService(session).create_product(tenant_context.tenant_id, payload, tenant_context.user_id)
    return ProductOut.model_validate(product)


@router.get("", response_model=ListResponse[ProductOut], dependencies=[Depends(require_permission(Permission.PRODUCT_READ))])
async def list_products(
    session: DbSession,
    tenant_context: CurrentTenant,
    pagination: Annotated[PaginationParams, Depends()],
    filters: Annotated[ProductFilterParams, Depends()],
) -> ListResponse[ProductOut]:
    products, total = await ProductService(session).list_products(
        tenant_context.tenant_id, pagination.offset, pagination.limit, filters
    )
    return ListResponse(
        items=[ProductOut.model_validate(p) for p in products],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
    )


@router.get("/{product_id}", response_model=ProductOut, dependencies=[Depends(require_permission(Permission.PRODUCT_READ))])
async def get_product(product_id: uuid.UUID, session: DbSession, tenant_context: CurrentTenant) -> ProductOut:
    product = await ProductService(session).get_product_or_404(tenant_context.tenant_id, product_id)
    return ProductOut.model_validate(product)


@router.patch("/{product_id}", response_model=ProductOut, dependencies=[Depends(require_permission(Permission.PRODUCT_WRITE))])
async def update_product(
    product_id: uuid.UUID, payload: ProductUpdate, session: DbSession, tenant_context: CurrentTenant
) -> ProductOut:
    product = await ProductService(session).update_product(
        tenant_context.tenant_id, product_id, payload, tenant_context.user_id
    )
    return ProductOut.model_validate(product)


@router.delete("/{product_id}", status_code=204, dependencies=[Depends(require_permission(Permission.PRODUCT_WRITE))])
async def delete_product(product_id: uuid.UUID, session: DbSession, tenant_context: CurrentTenant) -> None:
    await ProductService(session).soft_delete_product(tenant_context.tenant_id, product_id, tenant_context.user_id)
