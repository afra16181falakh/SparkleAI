import uuid
from typing import Annotated

from fastapi import APIRouter, Depends

from app.dependencies.db import DbSession
from app.dependencies.rbac import require_permission, require_tenant_scope
from app.dependencies.tenant import CurrentTenant
from app.schemas.common import ListResponse, PaginationParams
from app.schemas.product_variant import ProductVariantCreate, ProductVariantOut, ProductVariantUpdate
from app.services.product_variant_service import ProductVariantService
from app.utils.permissions import Permission

router = APIRouter(
    prefix="/products/{product_id}/variants", tags=["product-variants"], dependencies=[Depends(require_tenant_scope)]
)


@router.post("", response_model=ProductVariantOut, dependencies=[Depends(require_permission(Permission.PRODUCT_WRITE))])
async def create_variant(
    product_id: uuid.UUID, payload: ProductVariantCreate, session: DbSession, tenant_context: CurrentTenant
) -> ProductVariantOut:
    variant = await ProductVariantService(session).create_variant(
        tenant_context.tenant_id, product_id, payload, tenant_context.user_id
    )
    return ProductVariantOut.model_validate(variant)


@router.get(
    "", response_model=ListResponse[ProductVariantOut], dependencies=[Depends(require_permission(Permission.PRODUCT_READ))]
)
async def list_variants(
    product_id: uuid.UUID,
    session: DbSession,
    tenant_context: CurrentTenant,
    pagination: Annotated[PaginationParams, Depends()],
) -> ListResponse[ProductVariantOut]:
    variants, total = await ProductVariantService(session).list_variants(
        tenant_context.tenant_id, product_id, pagination.offset, pagination.limit
    )
    return ListResponse(
        items=[ProductVariantOut.model_validate(v) for v in variants],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
    )


@router.patch(
    "/{variant_id}", response_model=ProductVariantOut, dependencies=[Depends(require_permission(Permission.PRODUCT_WRITE))]
)
async def update_variant(
    product_id: uuid.UUID,
    variant_id: uuid.UUID,
    payload: ProductVariantUpdate,
    session: DbSession,
    tenant_context: CurrentTenant,
) -> ProductVariantOut:
    variant = await ProductVariantService(session).update_variant(
        tenant_context.tenant_id, variant_id, payload, tenant_context.user_id
    )
    return ProductVariantOut.model_validate(variant)


@router.delete("/{variant_id}", status_code=204, dependencies=[Depends(require_permission(Permission.PRODUCT_WRITE))])
async def delete_variant(
    product_id: uuid.UUID, variant_id: uuid.UUID, session: DbSession, tenant_context: CurrentTenant
) -> None:
    await ProductVariantService(session).delete_variant(tenant_context.tenant_id, variant_id, tenant_context.user_id)
