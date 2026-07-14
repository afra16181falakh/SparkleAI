import uuid
from typing import Annotated

from fastapi import APIRouter, Depends

from app.dependencies.db import DbSession
from app.dependencies.rbac import require_permission, require_tenant_scope
from app.dependencies.tenant import CurrentTenant
from app.schemas.api_key import ApiKeyCreate, ApiKeyCreateResponse, ApiKeyOut
from app.schemas.common import ListResponse, PaginationParams
from app.services.api_key_service import ApiKeyService
from app.utils.permissions import Permission

router = APIRouter(
    prefix="/api-keys",
    tags=["api-keys"],
    dependencies=[Depends(require_tenant_scope), Depends(require_permission(Permission.API_KEY_MANAGE))],
)


@router.post("", response_model=ApiKeyCreateResponse)
async def create_api_key(payload: ApiKeyCreate, session: DbSession, tenant_context: CurrentTenant) -> ApiKeyCreateResponse:
    api_key, raw_key = await ApiKeyService(session).create_api_key(tenant_context.tenant_id, payload, tenant_context.user_id)
    return ApiKeyCreateResponse(**ApiKeyOut.model_validate(api_key).model_dump(), api_key=raw_key)


@router.get("", response_model=ListResponse[ApiKeyOut])
async def list_api_keys(
    session: DbSession, tenant_context: CurrentTenant, pagination: Annotated[PaginationParams, Depends()]
) -> ListResponse[ApiKeyOut]:
    keys, total = await ApiKeyService(session).list_api_keys(tenant_context.tenant_id, pagination.offset, pagination.limit)
    return ListResponse(
        items=[ApiKeyOut.model_validate(k) for k in keys], total=total, page=pagination.page, page_size=pagination.page_size
    )


@router.delete("/{api_key_id}", status_code=204)
async def revoke_api_key(api_key_id: uuid.UUID, session: DbSession, tenant_context: CurrentTenant) -> None:
    await ApiKeyService(session).revoke_api_key(tenant_context.tenant_id, api_key_id, tenant_context.user_id)
