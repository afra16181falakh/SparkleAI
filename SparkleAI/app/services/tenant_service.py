import uuid

from app.core.exceptions import ConflictError, NotFoundError, PermissionDeniedError
from app.models.brand_profile import BrandProfile
from app.models.tenant import Tenant
from app.repositories.tenant_repository import TenantRepository
from app.schemas.tenant import BrandProfileUpdate, TenantCreate, TenantUpdate
from app.services.audit_service import AuditService
from app.services.rbac_service import RBACService
from app.utils.enums import ActorType


class TenantService:
    def __init__(self, session):
        self.session = session
        self.repo = TenantRepository(session)
        self.audit = AuditService(session)

    async def create_tenant(self, payload: TenantCreate, actor_user_id: uuid.UUID) -> Tenant:
        if await self.repo.get_by_slug(payload.slug) is not None:
            raise ConflictError(f"Tenant slug '{payload.slug}' is already taken")

        tenant = Tenant(name=payload.name, slug=payload.slug, plan=payload.plan)
        self.repo.add(tenant)
        await self.repo.flush()

        brand_profile = BrandProfile(tenant_id=tenant.id, display_name=payload.name)
        self.repo.add_brand_profile(brand_profile)

        # Idempotent: safe even if another tenant creation already seeded these.
        await RBACService(self.session).bootstrap_system_roles()

        self.audit.record(
            tenant_id=tenant.id,
            actor_user_id=actor_user_id,
            actor_type=ActorType.USER,
            action="tenant.create",
            entity_type="tenant",
            entity_id=tenant.id,
            after_state={"name": tenant.name, "slug": tenant.slug, "plan": tenant.plan},
        )
        await self.repo.flush()
        return tenant

    async def get_tenant_or_404(self, tenant_id: uuid.UUID) -> Tenant:
        tenant = await self.repo.get_by_id(tenant_id)
        if tenant is None:
            raise NotFoundError(f"Tenant {tenant_id} not found")
        return tenant

    async def assert_viewable_by(self, tenant_id: uuid.UUID, requester_tenant_id: uuid.UUID | None, is_superuser: bool) -> None:
        if is_superuser:
            return
        if requester_tenant_id != tenant_id:
            raise PermissionDeniedError("Cannot access another tenant's data")

    async def list_tenants(self, offset: int, limit: int) -> tuple[list[Tenant], int]:
        return await self.repo.list_all(offset, limit)

    async def update_tenant(self, tenant_id: uuid.UUID, payload: TenantUpdate, actor_user_id: uuid.UUID) -> Tenant:
        tenant = await self.get_tenant_or_404(tenant_id)
        before = {"name": tenant.name, "status": tenant.status.value, "plan": tenant.plan}

        updates = payload.model_dump(exclude_unset=True)
        for field, value in updates.items():
            setattr(tenant, field, value)
        await self.repo.flush()

        self.audit.record(
            tenant_id=tenant.id,
            actor_user_id=actor_user_id,
            actor_type=ActorType.USER,
            action="tenant.update",
            entity_type="tenant",
            entity_id=tenant.id,
            before_state=before,
            after_state=updates,
        )
        return tenant

    async def get_brand_profile_or_404(self, tenant_id: uuid.UUID) -> BrandProfile:
        profile = await self.repo.get_brand_profile(tenant_id)
        if profile is None:
            raise NotFoundError(f"Brand profile for tenant {tenant_id} not found")
        return profile

    async def update_brand_profile(
        self, tenant_id: uuid.UUID, payload: BrandProfileUpdate, actor_user_id: uuid.UUID
    ) -> BrandProfile:
        profile = await self.get_brand_profile_or_404(tenant_id)
        updates = payload.model_dump(exclude_unset=True)
        for field, value in updates.items():
            setattr(profile, field, value)
        await self.repo.flush()

        self.audit.record(
            tenant_id=tenant_id,
            actor_user_id=actor_user_id,
            actor_type=ActorType.USER,
            action="brand_profile.update",
            entity_type="brand_profile",
            entity_id=profile.id,
            after_state=updates,
        )
        return profile
