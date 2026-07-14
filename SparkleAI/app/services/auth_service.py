import uuid
from datetime import datetime, timezone

from app.core.exceptions import InvalidCredentialsError
from app.core.security import (
    TokenType,
    create_access_token,
    create_refresh_token,
    decode_token,
    verify_password,
)
from app.dependencies.tenant import resolve_tenant_by_slug_or_404
from app.models.user import User
from app.repositories.rbac_repository import RBACRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth import TokenPair
from app.services.audit_service import AuditService
from app.utils.enums import ActorType
from app.utils.permissions import Permission


class AuthService:
    def __init__(self, session):
        self.session = session
        self.user_repo = UserRepository(session)
        self.audit = AuditService(session)

    async def _issue_tokens(self, user: User) -> TokenPair:
        return TokenPair(
            access_token=create_access_token(user.id, user.tenant_id, user.is_superuser),
            refresh_token=create_refresh_token(user.id, user.tenant_id),
        )

    async def login(self, tenant_slug: str, email: str, password: str) -> tuple[TokenPair, User]:
        tenant = await resolve_tenant_by_slug_or_404(self.session, tenant_slug)
        user = await self.user_repo.get_by_email_in_tenant(tenant.id, email)
        if user is None or not verify_password(password, user.hashed_password):
            raise InvalidCredentialsError("Invalid email or password")
        if not user.is_active:
            raise InvalidCredentialsError("This account has been deactivated")

        user.last_login_at = datetime.now(timezone.utc)
        self.audit.record(
            tenant_id=tenant.id,
            actor_user_id=user.id,
            actor_type=ActorType.USER,
            action="user.login",
            entity_type="user",
            entity_id=user.id,
        )
        return await self._issue_tokens(user), user

    async def superuser_login(self, email: str, password: str) -> tuple[TokenPair, User]:
        user = await self.user_repo.get_superuser_by_email(email)
        if user is None or not verify_password(password, user.hashed_password):
            raise InvalidCredentialsError("Invalid email or password")
        if not user.is_active:
            raise InvalidCredentialsError("This account has been deactivated")

        user.last_login_at = datetime.now(timezone.utc)
        self.audit.record(
            tenant_id=None,
            actor_user_id=user.id,
            actor_type=ActorType.USER,
            action="superuser.login",
            entity_type="user",
            entity_id=user.id,
        )
        return await self._issue_tokens(user), user

    async def refresh_access_token(self, refresh_token: str) -> str:
        try:
            payload = decode_token(refresh_token, TokenType.REFRESH)
        except Exception as exc:
            raise InvalidCredentialsError("Invalid or expired refresh token") from exc

        user_id = uuid.UUID(payload["sub"])
        claimed_tenant_id = uuid.UUID(payload["tenant_id"]) if payload.get("tenant_id") else None

        user = await self.user_repo.get_by_id_any_tenant(user_id)
        if user is None or not user.is_active:
            raise InvalidCredentialsError("User not found or inactive")
        if user.tenant_id != claimed_tenant_id:
            raise InvalidCredentialsError("Token tenant no longer matches user")

        return create_access_token(user.id, user.tenant_id, user.is_superuser)

    async def get_permissions_for(self, user: User) -> list[str]:
        if user.is_superuser:
            return Permission.all()
        return sorted(await RBACRepository(self.session).get_user_permission_codes(user.id))
