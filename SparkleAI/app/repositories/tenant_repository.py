import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.brand_profile import BrandProfile
from app.models.tenant import Tenant


class TenantRepository:
    """Tenant is the root entity, not a tenant-owned child table, so lookups
    here are platform-level by design (no tenant_id filter to apply). Every
    router that exposes these must gate on the superuser/platform-admin
    permission itself — this repository has no scoping to fall back on."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, tenant_id: uuid.UUID) -> Tenant | None:
        result = await self.session.execute(select(Tenant).where(Tenant.id == tenant_id))
        return result.scalar_one_or_none()

    async def get_by_slug(self, slug: str) -> Tenant | None:
        result = await self.session.execute(select(Tenant).where(Tenant.slug == slug))
        return result.scalar_one_or_none()

    async def list_all(self, offset: int, limit: int) -> tuple[list[Tenant], int]:
        from sqlalchemy import func

        total = await self.session.scalar(select(func.count()).select_from(Tenant))
        result = await self.session.execute(select(Tenant).order_by(Tenant.created_at.desc()).offset(offset).limit(limit))
        return list(result.scalars().all()), total or 0

    def add(self, tenant: Tenant) -> Tenant:
        self.session.add(tenant)
        return tenant

    async def flush(self) -> None:
        await self.session.flush()

    async def get_brand_profile(self, tenant_id: uuid.UUID) -> BrandProfile | None:
        result = await self.session.execute(select(BrandProfile).where(BrandProfile.tenant_id == tenant_id))
        return result.scalar_one_or_none()

    def add_brand_profile(self, brand_profile: BrandProfile) -> BrandProfile:
        self.session.add(brand_profile)
        return brand_profile
