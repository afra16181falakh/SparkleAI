"""Idempotent local-dev seed: a demo tenant, its brand profile, the system
RBAC roles/permissions, and a tenant_admin user you can log in as
immediately. Safe to re-run — every step checks for existing rows first.

Run inside the backend container (recommended, since it already has the
right DATABASE_URL for the docker network):

    docker compose exec backend python -m scripts.seed_data

Or against a host-based Postgres (DATABASE_URL from your local .env):

    python -m scripts.seed_data
"""

import asyncio

from app.db.session import AsyncSessionLocal
from app.models.brand_profile import BrandProfile
from app.models.tenant import Tenant
from app.repositories.tenant_repository import TenantRepository
from app.repositories.user_repository import UserRepository
from app.services.rbac_service import RBACService
from app.services.user_service import UserService
from app.schemas.user import UserCreate

DEMO_TENANT_SLUG = "demo"
DEMO_TENANT_NAME = "Demo Jewellery Co."
DEMO_ADMIN_EMAIL = "admin@demo.sparkleai.dev"
DEMO_ADMIN_PASSWORD = "ChangeMe123!"


async def seed() -> None:
    async with AsyncSessionLocal() as session:
        tenant_repo = TenantRepository(session)

        tenant = await tenant_repo.get_by_slug(DEMO_TENANT_SLUG)
        if tenant is None:
            tenant = Tenant(name=DEMO_TENANT_NAME, slug=DEMO_TENANT_SLUG, plan="free")
            tenant_repo.add(tenant)
            await tenant_repo.flush()
            print(f"Created tenant '{DEMO_TENANT_SLUG}' ({tenant.id})")
        else:
            print(f"Tenant '{DEMO_TENANT_SLUG}' already exists ({tenant.id})")

        if await tenant_repo.get_brand_profile(tenant.id) is None:
            tenant_repo.add_brand_profile(BrandProfile(tenant_id=tenant.id, display_name=DEMO_TENANT_NAME))
            print("Created brand profile")

        await RBACService(session).bootstrap_system_roles()
        print("Ensured system roles/permissions")

        user_repo = UserRepository(session)
        existing_admin = await user_repo.get_by_email_in_tenant(tenant.id, DEMO_ADMIN_EMAIL)
        if existing_admin is None:
            await UserService(session).create_user(
                tenant.id,
                UserCreate(
                    email=DEMO_ADMIN_EMAIL,
                    password=DEMO_ADMIN_PASSWORD,
                    full_name="Demo Admin",
                    role_names=["tenant_admin"],
                ),
                actor_user_id=None,
            )
            print(f"Created tenant_admin user '{DEMO_ADMIN_EMAIL}' / password '{DEMO_ADMIN_PASSWORD}'")
        else:
            print(f"User '{DEMO_ADMIN_EMAIL}' already exists")

        await session.commit()

    print("\nSeed complete. Log in with:")
    print(f"  X-Tenant-Slug: {DEMO_TENANT_SLUG}")
    print(f"  email:         {DEMO_ADMIN_EMAIL}")
    print(f"  password:      {DEMO_ADMIN_PASSWORD}")


if __name__ == "__main__":
    asyncio.run(seed())
