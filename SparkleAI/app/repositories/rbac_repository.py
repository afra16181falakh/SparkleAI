import uuid

from sqlalchemy import delete, or_, select

from app.models.rbac import Permission, Role, RolePermission, UserRole


class RBACRepository:
    def __init__(self, session):
        self.session = session

    # --- permissions ------------------------------------------------------
    async def get_permission_by_code(self, code: str) -> Permission | None:
        result = await self.session.execute(select(Permission).where(Permission.code == code))
        return result.scalar_one_or_none()

    async def ensure_permission(self, code: str, description: str = "") -> Permission:
        existing = await self.get_permission_by_code(code)
        if existing:
            return existing
        permission = Permission(code=code, description=description)
        self.session.add(permission)
        await self.session.flush()
        return permission

    # --- roles --------------------------------------------------------------
    async def get_role_by_name(self, name: str, tenant_id: uuid.UUID | None) -> Role | None:
        result = await self.session.execute(
            select(Role).where(Role.name == name, Role.tenant_id == tenant_id)
        )
        return result.scalar_one_or_none()

    async def ensure_system_role(self, name: str, description: str = "") -> Role:
        existing = await self.get_role_by_name(name, tenant_id=None)
        if existing:
            return existing
        role = Role(name=name, tenant_id=None, description=description, is_system=True)
        self.session.add(role)
        await self.session.flush()
        return role

    async def set_role_permissions(self, role_id: uuid.UUID, permission_ids: list[uuid.UUID]) -> None:
        await self.session.execute(delete(RolePermission).where(RolePermission.role_id == role_id))
        for permission_id in permission_ids:
            self.session.add(RolePermission(role_id=role_id, permission_id=permission_id))
        await self.session.flush()

    async def list_assignable_roles(self, tenant_id: uuid.UUID) -> list[Role]:
        """System roles (tenant_id NULL) plus this tenant's own custom roles."""
        result = await self.session.execute(
            select(Role).where(or_(Role.tenant_id.is_(None), Role.tenant_id == tenant_id))
        )
        return list(result.scalars().all())

    # --- user <-> role ------------------------------------------------------
    async def set_user_roles(self, user_id: uuid.UUID, role_ids: list[uuid.UUID]) -> None:
        await self.session.execute(delete(UserRole).where(UserRole.user_id == user_id))
        for role_id in role_ids:
            self.session.add(UserRole(user_id=user_id, role_id=role_id))
        await self.session.flush()

    async def get_user_permission_codes(self, user_id: uuid.UUID) -> set[str]:
        stmt = (
            select(Permission.code)
            .join(RolePermission, RolePermission.permission_id == Permission.id)
            .join(UserRole, UserRole.role_id == RolePermission.role_id)
            .where(UserRole.user_id == user_id)
        )
        result = await self.session.execute(stmt)
        return set(result.scalars().all())
