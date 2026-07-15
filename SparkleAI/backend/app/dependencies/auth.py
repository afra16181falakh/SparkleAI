from typing import Annotated

from fastapi import Depends

from app.core.exceptions import InvalidCredentialsError
from app.dependencies.db import DbSession
from app.dependencies.tenant import CurrentTenant
from app.models.user import User
from app.repositories.user_repository import UserRepository


async def get_current_user(session: DbSession, tenant_context: CurrentTenant) -> User:
    """Full User ORM row for endpoints that need more than the JWT claims
    (e.g. GET /auth/me). Not usable for API-key-authenticated requests —
    those have no backing user row."""
    if tenant_context.user_id is None:
        raise InvalidCredentialsError("This endpoint requires a user (JWT) principal, not an API key")

    user = await UserRepository(session).get_by_id_any_tenant(tenant_context.user_id)
    if user is None:
        raise InvalidCredentialsError("User not found")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
