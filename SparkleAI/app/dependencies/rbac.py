

from app.core.exceptions import PermissionDeniedError
from app.dependencies.tenant import CurrentTenant


def require_permission(code: str):
    async def _dependency(tenant_context: CurrentTenant) -> CurrentTenant:
        if not tenant_context.has_permission(code):
            raise PermissionDeniedError(f"Missing required permission: {code}")
        return tenant_context

    return _dependency


async def require_superuser(tenant_context: CurrentTenant) -> CurrentTenant:
    if not tenant_context.is_superuser:
        raise PermissionDeniedError("This action requires a platform superuser")
    return tenant_context


async def require_tenant_scope(tenant_context: CurrentTenant) -> CurrentTenant:
    """Guards routes that only make sense for a tenant-affiliated principal
    (i.e. not a platform superuser operating with tenant_id=None, and not an
    API key call sneaking into a JWT-only route)."""
    if tenant_context.tenant_id is None:
        raise PermissionDeniedError("This action requires a tenant-scoped principal")
    return tenant_context
