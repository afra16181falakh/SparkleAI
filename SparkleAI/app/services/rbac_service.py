import uuid

from app.core.exceptions import UnprocessableEntityError
from app.models.rbac import Role
from app.repositories.rbac_repository import RBACRepository
from app.utils.permissions import SYSTEM_ROLE_PERMISSIONS


class RBACService:
    def __init__(self, session):
        self.session = session
        self.repo = RBACRepository(session)

    async def bootstrap_system_roles(self) -> None:
        """Idempotent: ensures the permission catalog and the 3 system
        roles (tenant_admin/tenant_manager/tenant_viewer) exist with the
        right permission sets. Safe to call on every tenant creation — a
        fresh database gets them seeded on the very first call rather than
        depending on a separate seed script having been run first."""
        for role_name, codes in SYSTEM_ROLE_PERMISSIONS.items():
            role = await self.repo.ensure_system_role(role_name)
            permission_ids = [(await self.repo.ensure_permission(code)).id for code in codes]
            await self.repo.set_role_permissions(role.id, permission_ids)

    async def list_assignable_roles(self, tenant_id: uuid.UUID) -> list[Role]:
        return await self.repo.list_assignable_roles(tenant_id)

    async def resolve_role_ids(self, tenant_id: uuid.UUID, role_names: list[str]) -> list[uuid.UUID]:
        assignable = {role.name: role.id for role in await self.list_assignable_roles(tenant_id)}
        missing = set(role_names) - set(assignable)
        if missing:
            raise UnprocessableEntityError(f"Unknown role(s): {', '.join(sorted(missing))}")
        return [assignable[name] for name in role_names]

    async def set_user_roles(self, tenant_id: uuid.UUID, user_id: uuid.UUID, role_names: list[str]) -> None:
        role_ids = await self.resolve_role_ids(tenant_id, role_names)
        await self.repo.set_user_roles(user_id, role_ids)
