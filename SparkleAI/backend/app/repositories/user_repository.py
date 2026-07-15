import uuid

from sqlalchemy import Select, select

from app.models.user import User
from app.repositories.base_repository import BaseRepository


class UserRepository(BaseRepository[User]):
    model = User

    async def get_by_email_in_tenant(self, tenant_id: uuid.UUID, email: str) -> User | None:
        result = await self.session.execute(
            select(User).where(User.tenant_id == tenant_id, User.email == email)
        )
        return result.scalar_one_or_none()

    async def get_superuser_by_email(self, email: str) -> User | None:
        result = await self.session.execute(
            select(User).where(User.tenant_id.is_(None), User.email == email, User.is_superuser.is_(True))
        )
        return result.scalar_one_or_none()

    async def get_by_id_any_tenant(self, user_id: uuid.UUID) -> User | None:
        """Used only by the JWT auth dependency, which already trusts the
        signed token's tenant_id claim — every other caller must use the
        tenant-scoped get_by_id from BaseRepository."""
        result = await self.session.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    def _list_stmt(self, tenant_id: uuid.UUID) -> Select:
        return select(User).where(User.tenant_id == tenant_id).order_by(User.created_at.desc())

    async def list_in_tenant(self, tenant_id: uuid.UUID, offset: int, limit: int) -> tuple[list[User], int]:
        return await self.paginate(self._list_stmt(tenant_id), offset, limit)
