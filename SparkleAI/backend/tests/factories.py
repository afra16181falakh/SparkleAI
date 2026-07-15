"""Plain async helper functions for building test data through the real
service layer (not raw ORM inserts) wherever a service exists, so tests
exercise the same code path production traffic does — audit logging,
idempotent role bootstrap, etc. Falls back to direct ORM construction only
for things with no service (e.g. platform superusers)."""

import uuid
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, hash_password
from app.models.brand_profile import BrandProfile
from app.models.product import Product
from app.models.tenant import Tenant
from app.models.user import User
from app.repositories.tenant_repository import TenantRepository
from app.schemas.product import ProductCreate
from app.schemas.user import UserCreate
from app.services.product_service import ProductService
from app.services.rbac_service import RBACService
from app.services.user_service import UserService
from app.utils.enums import ProductCategory, ProductStatus


def unique_suffix() -> str:
    return uuid.uuid4().hex[:8]


async def create_tenant(session: AsyncSession, *, slug: str | None = None, name: str | None = None) -> Tenant:
    slug = slug or f"tenant-{unique_suffix()}"
    repo = TenantRepository(session)
    tenant = Tenant(name=name or slug.replace("-", " ").title(), slug=slug, plan="free")
    repo.add(tenant)
    await repo.flush()

    repo.add_brand_profile(BrandProfile(tenant_id=tenant.id, display_name=tenant.name))
    # Idempotent — same call the tenant-creation endpoint and seed script make.
    await RBACService(session).bootstrap_system_roles()
    await session.flush()
    return tenant


async def create_user(
    session: AsyncSession,
    tenant_id: uuid.UUID,
    *,
    email: str | None = None,
    password: str = "Password123!",
    full_name: str = "Test User",
    role_names: list[str] | None = None,
) -> User:
    email = email or f"user-{unique_suffix()}@example.com"
    user = await UserService(session).create_user(
        tenant_id,
        UserCreate(email=email, password=password, full_name=full_name, role_names=role_names or []),
        actor_user_id=None,
    )
    await session.flush()
    return user


async def create_superuser(
    session: AsyncSession, *, email: str | None = None, password: str = "SuperPass123!"
) -> User:
    """No service method creates a tenant_id=None platform superuser — this
    is deliberately a direct ORM insert for test setup only."""
    email = email or f"root-{unique_suffix()}@example.com"
    user = User(
        tenant_id=None,
        email=email,
        hashed_password=hash_password(password),
        full_name="Platform Superuser",
        is_superuser=True,
    )
    session.add(user)
    await session.flush()
    return user


async def create_product(
    session: AsyncSession,
    tenant_id: uuid.UUID,
    *,
    sku: str | None = None,
    name: str = "Test Product",
    category: ProductCategory = ProductCategory.RING,
    status: ProductStatus = ProductStatus.ACTIVE,
    price: str = "99.99",
) -> Product:
    payload = ProductCreate(
        sku=sku or f"SKU-{unique_suffix()}",
        name=name,
        category=category,
        price=price,
        status=status,
    )
    product = await ProductService(session).create_product(tenant_id, payload, actor_user_id=None)
    await session.flush()
    return product


def auth_headers(user: User) -> dict[str, str]:
    token = create_access_token(user.id, user.tenant_id, user.is_superuser)
    return {"Authorization": f"Bearer {token}"}


def utcnow() -> datetime:
    return datetime.now(timezone.utc)
