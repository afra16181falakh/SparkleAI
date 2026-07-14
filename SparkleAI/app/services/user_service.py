import uuid

from app.core.exceptions import ConflictError, NotFoundError
from app.core.security import hash_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate, UserUpdate
from app.services.audit_service import AuditService
from app.services.rbac_service import RBACService
from app.utils.enums import ActorType


class UserService:
    def __init__(self, session):
        self.session = session
        self.repo = UserRepository(session)
        self.audit = AuditService(session)

    async def create_user(self, tenant_id: uuid.UUID, payload: UserCreate, actor_user_id: uuid.UUID) -> User:
        if await self.repo.get_by_email_in_tenant(tenant_id, payload.email) is not None:
            raise ConflictError(f"Email '{payload.email}' is already in use for this tenant")

        user = User(
            tenant_id=tenant_id,
            email=payload.email,
            hashed_password=hash_password(payload.password),
            full_name=payload.full_name,
        )
        self.repo.add(user)
        await self.repo.flush()

        if payload.role_names:
            await RBACService(self.session).set_user_roles(tenant_id, user.id, payload.role_names)

        self.audit.record(
            tenant_id=tenant_id,
            actor_user_id=actor_user_id,
            actor_type=ActorType.USER,
            action="user.create",
            entity_type="user",
            entity_id=user.id,
            after_state={"email": user.email, "full_name": user.full_name, "roles": payload.role_names},
        )
        return user

    async def get_user_or_404(self, tenant_id: uuid.UUID, user_id: uuid.UUID) -> User:
        user = await self.repo.get_by_id(tenant_id, user_id)
        if user is None:
            raise NotFoundError(f"User {user_id} not found")
        return user

    async def list_users(self, tenant_id: uuid.UUID, offset: int, limit: int) -> tuple[list[User], int]:
        return await self.repo.list_in_tenant(tenant_id, offset, limit)

    async def update_user(
        self, tenant_id: uuid.UUID, user_id: uuid.UUID, payload: UserUpdate, actor_user_id: uuid.UUID
    ) -> User:
        user = await self.get_user_or_404(tenant_id, user_id)
        before = {"full_name": user.full_name, "is_active": user.is_active}
        updates = payload.model_dump(exclude_unset=True)
        for field, value in updates.items():
            setattr(user, field, value)
        await self.repo.flush()

        self.audit.record(
            tenant_id=tenant_id,
            actor_user_id=actor_user_id,
            actor_type=ActorType.USER,
            action="user.update",
            entity_type="user",
            entity_id=user.id,
            before_state=before,
            after_state=updates,
        )
        return user

    async def assign_roles(
        self, tenant_id: uuid.UUID, user_id: uuid.UUID, role_names: list[str], actor_user_id: uuid.UUID
    ) -> None:
        await self.get_user_or_404(tenant_id, user_id)
        await RBACService(self.session).set_user_roles(tenant_id, user_id, role_names)
        self.audit.record(
            tenant_id=tenant_id,
            actor_user_id=actor_user_id,
            actor_type=ActorType.USER,
            action="user.assign_roles",
            entity_type="user",
            entity_id=user_id,
            after_state={"roles": role_names},
        )
