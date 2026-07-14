import uuid

from app.core.exceptions import NotFoundError
from app.core.security import generate_api_key, hash_api_key
from app.models.api_key import ApiKey
from app.repositories.api_key_repository import ApiKeyRepository
from app.schemas.api_key import ApiKeyCreate
from app.services.audit_service import AuditService
from app.utils.enums import ActorType


class ApiKeyService:
    def __init__(self, session):
        self.session = session
        self.repo = ApiKeyRepository(session)
        self.audit = AuditService(session)

    async def create_api_key(
        self, tenant_id: uuid.UUID, payload: ApiKeyCreate, actor_user_id: uuid.UUID
    ) -> tuple[ApiKey, str]:
        raw_key, prefix = generate_api_key()
        api_key = ApiKey(
            tenant_id=tenant_id,
            name=payload.name,
            key_prefix=prefix,
            hashed_key=hash_api_key(raw_key),
            scopes=payload.scopes,
            expires_at=payload.expires_at,
        )
        self.repo.add(api_key)
        await self.repo.flush()

        self.audit.record(
            tenant_id=tenant_id,
            actor_user_id=actor_user_id,
            actor_type=ActorType.USER,
            action="api_key.create",
            entity_type="api_key",
            entity_id=api_key.id,
            after_state={"name": api_key.name, "scopes": payload.scopes},
        )
        return api_key, raw_key

    async def list_api_keys(self, tenant_id: uuid.UUID, offset: int, limit: int) -> tuple[list[ApiKey], int]:
        from sqlalchemy import select

        stmt = select(ApiKey).where(ApiKey.tenant_id == tenant_id).order_by(ApiKey.created_at.desc())
        return await self.repo.paginate(stmt, offset, limit)

    async def revoke_api_key(self, tenant_id: uuid.UUID, api_key_id: uuid.UUID, actor_user_id: uuid.UUID) -> None:
        api_key = await self.repo.get_by_id(tenant_id, api_key_id)
        if api_key is None:
            raise NotFoundError(f"API key {api_key_id} not found")
        api_key.is_active = False
        await self.repo.flush()

        self.audit.record(
            tenant_id=tenant_id,
            actor_user_id=actor_user_id,
            actor_type=ActorType.USER,
            action="api_key.revoke",
            entity_type="api_key",
            entity_id=api_key.id,
        )
