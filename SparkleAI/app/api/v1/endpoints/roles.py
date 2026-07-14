from fastapi import APIRouter, Depends

from app.dependencies.db import DbSession
from app.dependencies.rbac import require_permission, require_tenant_scope
from app.dependencies.tenant import CurrentTenant
from app.schemas.rbac import RoleOut
from app.services.rbac_service import RBACService
from app.utils.permissions import Permission

router = APIRouter(
    prefix="/roles",
    tags=["roles"],
    dependencies=[Depends(require_tenant_scope), Depends(require_permission(Permission.USER_READ))],
)


@router.get("", response_model=list[RoleOut])
async def list_assignable_roles(session: DbSession, tenant_context: CurrentTenant) -> list[RoleOut]:
    roles = await RBACService(session).list_assignable_roles(tenant_context.tenant_id)
    return [RoleOut.model_validate(r) for r in roles]
