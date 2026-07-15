"""Permission codes and the default system-role → permission mapping used
when seeding roles. Enforcement itself always queries the actual
role_permissions rows via RBACRepository — this module is the source of
truth for what codes exist and how the seed script wires them up, not a
runtime shortcut that bypasses the DB."""


class Permission:
    TENANT_READ = "tenant:read"
    TENANT_WRITE = "tenant:write"
    USER_READ = "user:read"
    USER_WRITE = "user:write"
    ROLE_MANAGE = "role:manage"
    PRODUCT_READ = "product:read"
    PRODUCT_WRITE = "product:write"
    ASSET_READ = "asset:read"
    ASSET_WRITE = "asset:write"
    UPLOAD_CREATE = "upload:create"
    TRYON_READ = "tryon:read"
    ANALYTICS_READ = "analytics:read"
    API_KEY_MANAGE = "apikey:manage"
    ADMIN_REPORT_READ = "admin_report:read"

    @classmethod
    def all(cls) -> list[str]:
        return [
            v
            for k, v in vars(cls).items()
            if not k.startswith("_") and isinstance(v, str)
        ]


SYSTEM_ROLE_PERMISSIONS: dict[str, list[str]] = {
    "tenant_admin": [
        Permission.TENANT_READ,
        Permission.TENANT_WRITE,
        Permission.USER_READ,
        Permission.USER_WRITE,
        Permission.ROLE_MANAGE,
        Permission.PRODUCT_READ,
        Permission.PRODUCT_WRITE,
        Permission.ASSET_READ,
        Permission.ASSET_WRITE,
        Permission.UPLOAD_CREATE,
        Permission.TRYON_READ,
        Permission.ANALYTICS_READ,
        Permission.API_KEY_MANAGE,
        Permission.ADMIN_REPORT_READ,
    ],
    "tenant_manager": [
        Permission.PRODUCT_READ,
        Permission.PRODUCT_WRITE,
        Permission.ASSET_READ,
        Permission.ASSET_WRITE,
        Permission.UPLOAD_CREATE,
        Permission.TRYON_READ,
        Permission.ANALYTICS_READ,
        Permission.ADMIN_REPORT_READ,
    ],
    "tenant_viewer": [
        Permission.PRODUCT_READ,
        Permission.ASSET_READ,
        Permission.TRYON_READ,
        Permission.ANALYTICS_READ,
        Permission.ADMIN_REPORT_READ,
    ],
}
