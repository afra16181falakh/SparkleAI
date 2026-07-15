from sqlalchemy import select

from app.models.api_key import ApiKey
from app.repositories.base_repository import BaseRepository


class ApiKeyRepository(BaseRepository[ApiKey]):
    model = ApiKey

    async def get_by_hashed_key(self, hashed_key: str) -> ApiKey | None:
        """Global lookup by hash — the tenant isn't known until the key is
        resolved, unlike every other repository method. Callers must still
        check `is_active`/`expires_at` and use the resulting `tenant_id` to
        build the TenantContext; nothing downstream skips tenant scoping."""
        result = await self.session.execute(select(ApiKey).where(ApiKey.hashed_key == hashed_key))
        return result.scalar_one_or_none()
