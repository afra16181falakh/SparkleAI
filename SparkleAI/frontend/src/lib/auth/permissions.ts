/**
 * Mirrors app/utils/permissions.py exactly. This is for UI purposes only
 * (hide/disable actions a user can't perform) — the backend is the only
 * real enforcement point; every mutation still gets checked server-side
 * regardless of what the UI shows.
 */
export const Permission = {
  TENANT_READ: "tenant:read",
  TENANT_WRITE: "tenant:write",
  USER_READ: "user:read",
  USER_WRITE: "user:write",
  ROLE_MANAGE: "role:manage",
  PRODUCT_READ: "product:read",
  PRODUCT_WRITE: "product:write",
  ASSET_READ: "asset:read",
  ASSET_WRITE: "asset:write",
  UPLOAD_CREATE: "upload:create",
  TRYON_READ: "tryon:read",
  ANALYTICS_READ: "analytics:read",
  API_KEY_MANAGE: "apikey:manage",
  ADMIN_REPORT_READ: "admin_report:read",
} as const;

export type PermissionCode = (typeof Permission)[keyof typeof Permission];

export function hasPermission(
  permissions: string[] | undefined,
  isSuperuser: boolean | undefined,
  code: PermissionCode,
): boolean {
  if (isSuperuser) return true;
  return !!permissions?.includes(code);
}
