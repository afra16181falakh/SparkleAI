"""Import every mapped model so Base.metadata is fully populated before
Alembic autogenerate or app startup configures the mappers. String-based
relationship() forward refs elsewhere rely on this module being imported
first."""

from app.models.analytics_event import AnalyticsEvent
from app.models.api_key import ApiKey
from app.models.audit_log import AuditLog
from app.models.brand_profile import BrandProfile
from app.models.jewellery_asset import JewelleryAsset
from app.models.product import Product
from app.models.product_variant import ProductVariant
from app.models.rbac import Permission, Role, RolePermission, UserRole
from app.models.tenant import Tenant
from app.models.tryon_session import TryonSession
from app.models.user import User

__all__ = [
    "AnalyticsEvent",
    "ApiKey",
    "AuditLog",
    "BrandProfile",
    "JewelleryAsset",
    "Permission",
    "Product",
    "ProductVariant",
    "Role",
    "RolePermission",
    "Tenant",
    "TryonSession",
    "User",
    "UserRole",
]
