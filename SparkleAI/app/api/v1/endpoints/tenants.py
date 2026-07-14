import uuid
from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.exceptions import PermissionDeniedError
from app.dependencies.db import DbSession
from app.dependencies.rbac import require_permission, require_superuser
from app.dependencies.tenant import CurrentTenant
from app.schemas.common import ListResponse, PaginationParams
from app.schemas.tenant import BrandProfileOut, BrandProfileUpdate, TenantCreate, TenantOut, TenantUpdate
from app.schemas.user import UserCreate, UserOut
from app.services.tenant_service import TenantService
from app.services.user_service import UserService
from app.utils.permissions import Permission

router = APIRouter(prefix="/tenants", tags=["tenants"])


@router.post("", response_model=TenantOut, dependencies=[Depends(require_superuser)])
async def create_tenant(payload: TenantCreate, session: DbSession, tenant_context: CurrentTenant) -> TenantOut:
    """Platform-level onboarding of a new brand. Superuser only."""
    tenant = await TenantService(session).create_tenant(payload, tenant_context.user_id)
    return TenantOut.model_validate(tenant)


@router.get("", response_model=ListResponse[TenantOut], dependencies=[Depends(require_superuser)])
async def list_tenants(session: DbSession, pagination: Annotated[PaginationParams, Depends()]) -> ListResponse[TenantOut]:
    tenants, total = await TenantService(session).list_tenants(pagination.offset, pagination.limit)
    return ListResponse(
        items=[TenantOut.model_validate(t) for t in tenants],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
    )


@router.get("/me", response_model=TenantOut)
async def get_my_tenant(session: DbSession, tenant_context: CurrentTenant) -> TenantOut:
    if tenant_context.tenant_id is None:
        raise PermissionDeniedError("Superusers have no single 'my tenant' — use GET /tenants/{id}")
    tenant = await TenantService(session).get_tenant_or_404(tenant_context.tenant_id)
    return TenantOut.model_validate(tenant)


@router.get("/{tenant_id}", response_model=TenantOut)
async def get_tenant(tenant_id: uuid.UUID, session: DbSession, tenant_context: CurrentTenant) -> TenantOut:
    service = TenantService(session)
    await service.assert_viewable_by(tenant_id, tenant_context.tenant_id, tenant_context.is_superuser)
    tenant = await service.get_tenant_or_404(tenant_id)
    return TenantOut.model_validate(tenant)


@router.patch("/me", response_model=TenantOut, dependencies=[Depends(require_permission(Permission.TENANT_WRITE))])
async def update_my_tenant(payload: TenantUpdate, session: DbSession, tenant_context: CurrentTenant) -> TenantOut:
    if tenant_context.tenant_id is None:
        raise PermissionDeniedError("Superusers should use PATCH /tenants/{id}")
    tenant = await TenantService(session).update_tenant(tenant_context.tenant_id, payload, tenant_context.user_id)
    return TenantOut.model_validate(tenant)


@router.patch("/{tenant_id}", response_model=TenantOut, dependencies=[Depends(require_superuser)])
async def update_tenant(tenant_id: uuid.UUID, payload: TenantUpdate, session: DbSession, tenant_context: CurrentTenant) -> TenantOut:
    tenant = await TenantService(session).update_tenant(tenant_id, payload, tenant_context.user_id)
    return TenantOut.model_validate(tenant)


@router.get("/me/brand-profile", response_model=BrandProfileOut)
async def get_my_brand_profile(session: DbSession, tenant_context: CurrentTenant) -> BrandProfileOut:
    if tenant_context.tenant_id is None:
        raise PermissionDeniedError("Superusers have no brand profile")
    profile = await TenantService(session).get_brand_profile_or_404(tenant_context.tenant_id)
    return BrandProfileOut.model_validate(profile)


@router.patch(
    "/me/brand-profile",
    response_model=BrandProfileOut,
    dependencies=[Depends(require_permission(Permission.TENANT_WRITE))],
)
async def update_my_brand_profile(
    payload: BrandProfileUpdate, session: DbSession, tenant_context: CurrentTenant
) -> BrandProfileOut:
    profile = await TenantService(session).update_brand_profile(tenant_context.tenant_id, payload, tenant_context.user_id)
    return BrandProfileOut.model_validate(profile)


@router.post("/{tenant_id}/bootstrap-admin", response_model=UserOut, dependencies=[Depends(require_superuser)])
async def bootstrap_tenant_admin(tenant_id: uuid.UUID, payload: UserCreate, session: DbSession, tenant_context: CurrentTenant) -> UserOut:
    """Creates the first tenant_admin user for a brand-new tenant. Superuser
    only — there is no tenant_admin yet to call the regular /users endpoint
    for a tenant that was just created."""
    force_admin_payload = payload.model_copy(update={"role_names": ["tenant_admin"]})
    user = await UserService(session).create_user(tenant_id, force_admin_payload, tenant_context.user_id)
    return UserOut.model_validate(user)
