from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.dependencies.auth import CurrentUser
from app.dependencies.db import DbSession
from app.dependencies.tenant import get_tenant_slug_from_request
from app.core.exceptions import UnprocessableEntityError
from app.schemas.auth import AccessTokenResponse, CurrentUserOut, LoginRequest, RefreshRequest, TokenPair
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenPair)
async def login(
    payload: LoginRequest,
    session: DbSession,
    tenant_slug: Annotated[str | None, Depends(get_tenant_slug_from_request)],
) -> TokenPair:
    """Tenant-scoped login for brand dashboard users. The tenant is resolved
    server-side from subdomain / X-Tenant-Slug header / ?brand= query param
    — the same first-class resolution mechanism the public storefront uses
    — never from a client-asserted tenant_id in the request body."""
    if not tenant_slug:
        raise UnprocessableEntityError(
            "Could not determine tenant from request (subdomain, X-Tenant-Slug header, or ?brand=)"
        )
    tokens, _ = await AuthService(session).login(tenant_slug, payload.email, payload.password)
    return tokens


@router.post("/superuser-login", response_model=TokenPair)
async def superuser_login(payload: LoginRequest, session: DbSession) -> TokenPair:
    """Platform-level login, not tied to any tenant."""
    tokens, _ = await AuthService(session).superuser_login(payload.email, payload.password)
    return tokens


@router.post("/refresh", response_model=AccessTokenResponse)
async def refresh(payload: RefreshRequest, session: DbSession) -> AccessTokenResponse:
    access_token = await AuthService(session).refresh_access_token(payload.refresh_token)
    return AccessTokenResponse(access_token=access_token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout() -> None:
    """JWTs here are stateless with no server-side revocation list, so this
    is a client-side instruction to discard tokens, not a real invalidation.
    A future iteration adding refresh-token revocation would make this
    endpoint actually blocklist the token."""
    return None


@router.get("/me", response_model=CurrentUserOut)
async def get_me(current_user: CurrentUser, session: DbSession) -> CurrentUserOut:
    permissions = await AuthService(session).get_permissions_for(current_user)
    return CurrentUserOut(
        id=current_user.id,
        tenant_id=current_user.tenant_id,
        email=current_user.email,
        full_name=current_user.full_name,
        is_superuser=current_user.is_superuser,
        permissions=permissions,
    )
