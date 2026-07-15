import createClient, { type Middleware } from "openapi-fetch";
import type { paths } from "./schema";
import { authCookies } from "@/lib/auth/cookies";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8001";

// Single in-flight refresh promise so concurrent 401s don't each fire their
// own POST /auth/refresh — every caller awaits the same one.
let refreshPromise: Promise<string | null> | null = null;

async function refreshAccessToken(): Promise<string | null> {
  const refreshToken = authCookies.getRefreshToken();
  if (!refreshToken) return null;

  if (!refreshPromise) {
    refreshPromise = fetch(`${API_BASE_URL}/api/v1/auth/refresh`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh_token: refreshToken }),
    })
      .then(async (res) => {
        if (!res.ok) return null;
        const body = (await res.json()) as { access_token: string };
        authCookies.setAccessToken(body.access_token);
        return body.access_token;
      })
      .catch(() => null)
      .finally(() => {
        refreshPromise = null;
      });
  }
  return refreshPromise;
}

function isAuthEndpoint(url: string): boolean {
  return url.includes("/api/v1/auth/login") || url.includes("/api/v1/auth/refresh") || url.includes("/api/v1/auth/superuser-login");
}

const authMiddleware: Middleware = {
  async onRequest({ request }) {
    const accessToken = authCookies.getAccessToken();
    if (accessToken) {
      request.headers.set("Authorization", `Bearer ${accessToken}`);
    }
    const tenantSlug = authCookies.getTenantSlug();
    if (tenantSlug) {
      request.headers.set("X-Tenant-Slug", tenantSlug);
    }
    return request;
  },

  async onResponse({ request, response }) {
    if (response.status !== 401 || isAuthEndpoint(request.url)) {
      return response;
    }

    // Already retried once — don't loop forever.
    if (request.headers.get("X-Retried-After-Refresh")) {
      authCookies.clearAll();
      if (typeof window !== "undefined") window.location.href = "/login";
      return response;
    }

    const newAccessToken = await refreshAccessToken();
    if (!newAccessToken) {
      authCookies.clearAll();
      if (typeof window !== "undefined") window.location.href = "/login";
      return response;
    }

    const retryRequest = new Request(request, {
      headers: new Headers(request.headers),
    });
    retryRequest.headers.set("Authorization", `Bearer ${newAccessToken}`);
    retryRequest.headers.set("X-Retried-After-Refresh", "1");
    return fetch(retryRequest);
  },
};

export const apiClient = createClient<paths>({ baseUrl: API_BASE_URL });
apiClient.use(authMiddleware);

export { API_BASE_URL };
