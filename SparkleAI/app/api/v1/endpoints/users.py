import uuid
from typing import Annotated

from fastapi import APIRouter, Depends

from app.dependencies.db import DbSession
from app.dependencies.rbac import require_permission, require_tenant_scope
from app.dependencies.tenant import CurrentTenant
from app.schemas.common import ListResponse, PaginationParams
from app.schemas.user import RoleAssignRequest, UserCreate, UserOut, UserUpdate
from app.services.user_service import UserService
from app.utils.permissions import Permission

router = APIRouter(prefix="/users", tags=["users"], dependencies=[Depends(require_tenant_scope)])


@router.post("", response_model=UserOut, dependencies=[Depends(require_permission(Permission.USER_WRITE))])
async def create_user(payload: UserCreate, session: DbSession, tenant_context: CurrentTenant) -> UserOut:
    user = await UserService(session).create_user(tenant_context.tenant_id, payload, tenant_context.user_id)
    return UserOut.model_validate(user)


@router.get("", response_model=ListResponse[UserOut], dependencies=[Depends(require_permission(Permission.USER_READ))])
async def list_users(
    session: DbSession, tenant_context: CurrentTenant, pagination: Annotated[PaginationParams, Depends()]
) -> ListResponse[UserOut]:
    users, total = await UserService(session).list_users(tenant_context.tenant_id, pagination.offset, pagination.limit)
    return ListResponse(
        items=[UserOut.model_validate(u) for u in users], total=total, page=pagination.page, page_size=pagination.page_size
    )


@router.get("/{user_id}", response_model=UserOut, dependencies=[Depends(require_permission(Permission.USER_READ))])
async def get_user(user_id: uuid.UUID, session: DbSession, tenant_context: CurrentTenant) -> UserOut:
    user = await UserService(session).get_user_or_404(tenant_context.tenant_id, user_id)
    return UserOut.model_validate(user)


@router.patch("/{user_id}", response_model=UserOut, dependencies=[Depends(require_permission(Permission.USER_WRITE))])
async def update_user(
    user_id: uuid.UUID, payload: UserUpdate, session: DbSession, tenant_context: CurrentTenant
) -> UserOut:
    user = await UserService(session).update_user(tenant_context.tenant_id, user_id, payload, tenant_context.user_id)
    return UserOut.model_validate(user)


@router.put("/{user_id}/roles", status_code=204, dependencies=[Depends(require_permission(Permission.ROLE_MANAGE))])
async def assign_roles(
    user_id: uuid.UUID, payload: RoleAssignRequest, session: DbSession, tenant_context: CurrentTenant
) -> None:
    await UserService(session).assign_roles(tenant_context.tenant_id, user_id, payload.role_names, tenant_context.user_id)
