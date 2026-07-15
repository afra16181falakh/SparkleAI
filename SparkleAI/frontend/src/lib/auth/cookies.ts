/**
 * Thin cookie helpers for the two JWTs. Cookies (not localStorage) so that
 * `proxy.ts` (runs on the server/edge, no access to localStorage) can do an
 * optimistic "is there a token at all" check before a protected page renders.
 * Actual authorization still lives client-side in AuthProvider — proxy.ts is
 * a redirect-if-obviously-logged-out guard only, per Next.js's own guidance
 * that Proxy shouldn't carry full session/authz logic.
 */

const ACCESS_TOKEN_COOKIE = "sparkleai_access_token";
const REFRESH_TOKEN_COOKIE = "sparkleai_refresh_token";
const TENANT_SLUG_COOKIE = "sparkleai_tenant_slug";

function setCookie(name: string, value: string, maxAgeSeconds: number) {
  if (typeof document === "undefined") return;
  document.cookie = `${name}=${encodeURIComponent(value)}; path=/; max-age=${maxAgeSeconds}; samesite=lax`;
}

function getCookie(name: string): string | null {
  if (typeof document === "undefined") return null;
  const match = document.cookie.match(new RegExp(`(?:^|; )${name}=([^;]*)`));
  return match ? decodeURIComponent(match[1]) : null;
}

function deleteCookie(name: string) {
  if (typeof document === "undefined") return;
  document.cookie = `${name}=; path=/; max-age=0`;
}

// Access tokens expire in 15 minutes server-side; refresh tokens in 7 days
// (app/core/config.py defaults). Cookie lifetimes are set generously beyond
// that since the client-side expiry check is what actually gates use.
export const authCookies = {
  getAccessToken: () => getCookie(ACCESS_TOKEN_COOKIE),
  getRefreshToken: () => getCookie(REFRESH_TOKEN_COOKIE),
  getTenantSlug: () => getCookie(TENANT_SLUG_COOKIE),

  setTokens(accessToken: string, refreshToken: string) {
    setCookie(ACCESS_TOKEN_COOKIE, accessToken, 60 * 60 * 24);
    setCookie(REFRESH_TOKEN_COOKIE, refreshToken, 60 * 60 * 24 * 30);
  },
  setAccessToken(accessToken: string) {
    setCookie(ACCESS_TOKEN_COOKIE, accessToken, 60 * 60 * 24);
  },
  setTenantSlug(slug: string) {
    setCookie(TENANT_SLUG_COOKIE, slug, 60 * 60 * 24 * 30);
  },
  clearAll() {
    deleteCookie(ACCESS_TOKEN_COOKIE);
    deleteCookie(REFRESH_TOKEN_COOKIE);
    deleteCookie(TENANT_SLUG_COOKIE);
  },
};

export const ACCESS_TOKEN_COOKIE_NAME = ACCESS_TOKEN_COOKIE;
