import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Annotated, Literal

from fastapi import Depends, Header, Query, Request

from app.core.config import settings
from app.core.exceptions import InvalidCredentialsError, NotFoundError
from app.core.security import TokenType, decode_token, hash_api_key
from app.dependencies.db import DbSession
from app.models.tenant import Tenant
from app.models.user import User
from app.repositories.api_key_repository import ApiKeyRepository
from app.repositories.rbac_repository import RBACRepository
from app.repositories.tenant_repository import TenantRepository
from app.repositories.user_repository import UserRepository
from app.utils.enums import TenantStatus
from app.utils.permissions import Permission


@dataclass
class TenantContext:
    """Resolved once per request by get_tenant_context and passed down
    through services into repositories. tenant_id is the single value every
    tenant-scoped query is filtered on — nothing downstream re-derives it
    from the request body or query string."""

    tenant_id: uuid.UUID | None
    user_id: uuid.UUID | None
    is_superuser: bool
    permissions: set[str]
    auth_method: Literal["jwt", "api_key"]

    def has_permission(self, code: str) -> bool:
        return self.is_superuser or code in self.permissions


@dataclass
class PublicTenantContext:
    tenant_id: uuid.UUID
    slug: str


def get_tenant_slug_from_request(
    request: Request,
    x_tenant_slug: Annotated[str | None, Header(alias="X-Tenant-Slug")] = None,
    brand: Annotated[str | None, Query()] = None,
) -> str | None:
    """First-class resolution order for which brand a request belongs to:
    subdomain -> X-Tenant-Slug header -> ?brand= query param. Used by both
    the public storefront dependency and the tenant-scoped login flow, which
    both need to know "which brand" before anything else can happen."""
    host = request.headers.get("host", "")
    if settings.STOREFRONT_BASE_DOMAIN and host.endswith(f".{settings.STOREFRONT_BASE_DOMAIN}"):
        subdomain = host[: -(len(settings.STOREFRONT_BASE_DOMAIN) + 1)]
        if subdomain and "." not in subdomain:
            return subdomain

    if x_tenant_slug:
        return x_tenant_slug

    if brand:
        return brand

    return None


async def resolve_tenant_by_slug_or_404(session: DbSession, slug: str) -> Tenant:
    tenant_repo = TenantRepository(session)
    tenant = await tenant_repo.get_by_slug(slug)
    if tenant is None or tenant.status == TenantStatus.SUSPENDED:
        raise NotFoundError(f"No active tenant for slug '{slug}'")
    return tenant


async def get_public_tenant_context(
    session: DbSession,
    slug: Annotated[str | None, Depends(get_tenant_slug_from_request)],
) -> PublicTenantContext:
    """First-class dependency for shopper-facing storefront routes (catalog
    browsing, try-on sessions, analytics ingestion). Never trusts a tenant_id
    supplied by the client directly — only ever resolves it server-side from
    slug/subdomain, then every repository call downstream is scoped to it."""
    if not slug:
        raise NotFoundError("No tenant slug could be resolved from the request")
    tenant = await resolve_tenant_by_slug_or_404(session, slug)
    return PublicTenantContext(tenant_id=tenant.id, slug=tenant.slug)


PublicTenant = Annotated[PublicTenantContext, Depends(get_public_tenant_context)]


async def _build_jwt_tenant_context(session: DbSession, token: str) -> TenantContext:
    payload = decode_token(token, TokenType.ACCESS)
    user_id = uuid.UUID(payload["sub"])
    claimed_tenant_id = uuid.UUID(payload["tenant_id"]) if payload.get("tenant_id") else None

    user_repo = UserRepository(session)
    user: User | None = await user_repo.get_by_id_any_tenant(user_id)
    if user is None or not user.is_active:
        raise InvalidCredentialsError("User not found or inactive")
    # Defense in depth: the token's tenant_id claim must still match the
    # user's current tenant_id, in case the user was moved/removed since
    # the token was issued.
    if user.tenant_id != claimed_tenant_id:
        raise InvalidCredentialsError("Token tenant no longer matches user")

    if user.is_superuser:
        permissions = set(Permission.all())
    else:
        permissions = await RBACRepository(session).get_user_permission_codes(user.id)

    return TenantContext(
        tenant_id=user.tenant_id,
        user_id=user.id,
        is_superuser=user.is_superuser,
        permissions=permissions,
        auth_method="jwt",
    )


async def _build_api_key_tenant_context(session: DbSession, raw_key: str) -> TenantContext:
    api_key_repo = ApiKeyRepository(session)
    hashed = hash_api_key(raw_key)
    api_key = await api_key_repo.get_by_hashed_key(hashed)
    if api_key is None or not api_key.is_active:
        raise InvalidCredentialsError("Invalid or inactive API key")
    if api_key.expires_at is not None and api_key.expires_at < datetime.now(timezone.utc):
        raise InvalidCredentialsError("API key has expired")

    api_key.last_used_at = datetime.now(timezone.utc)

    return TenantContext(
        tenant_id=api_key.tenant_id,
        user_id=None,
        is_superuser=False,
        permissions=set(api_key.scopes),
        auth_method="api_key",
    )


async def get_tenant_context(
    request: Request,
    session: DbSession,
    x_api_key: Annotated[str | None, Header(alias="X-API-Key")] = None,
) -> TenantContext:
    """Authenticated (non-public) tenant resolution: JWT bearer token or API
    key, never a client-supplied tenant_id. Every admin/dashboard router
    depends on this (or require_permission()/require_superuser() built on
    top of it) instead of trusting anything in the request body."""
    auth_header = request.headers.get("authorization")
    if auth_header and auth_header.lower().startswith("bearer "):
        token = auth_header.split(" ", 1)[1]
        return await _build_jwt_tenant_context(session, token)

    if x_api_key:
        return await _build_api_key_tenant_context(session, x_api_key)

    raise InvalidCredentialsError("Missing bearer token or X-API-Key header")


CurrentTenant = Annotated[TenantContext, Depends(get_tenant_context)]
