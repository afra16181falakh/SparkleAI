"use client";

import { createContext, useCallback, useContext, useMemo, useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { apiClient, API_BASE_URL } from "@/lib/api/client";
import { unwrap } from "@/lib/api/unwrap";
import { authCookies } from "@/lib/auth/cookies";
import { hasPermission, type PermissionCode } from "@/lib/auth/permissions";
import type { components } from "@/lib/api/schema";

type CurrentUser = components["schemas"]["CurrentUserOut"];

interface LoginParams {
  tenantSlug: string;
  email: string;
  password: string;
}

interface AuthContextValue {
  user: CurrentUser | undefined;
  isLoading: boolean;
  isAuthenticated: boolean;
  login: (params: LoginParams) => Promise<void>;
  logout: () => void;
  can: (code: PermissionCode) => boolean;
}

const AuthContext = createContext<AuthContextValue | null>(null);

const ME_QUERY_KEY = ["auth", "me"] as const;

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const queryClient = useQueryClient();
  const router = useRouter();

  // Plain (non-state) reads of the cookie don't cause a re-render when
  // login()/logout() change it, which left `enabled` below permanently
  // stuck at whatever it was on first mount (false, pre-login) — the query
  // never turned on and the dashboard sat on its loading skeleton forever.
  // State makes it reactive.
  const [hasToken, setHasToken] = useState(
    () => typeof window !== "undefined" && !!authCookies.getAccessToken(),
  );

  const meQuery = useQuery({
    queryKey: ME_QUERY_KEY,
    queryFn: async () => unwrap(await apiClient.GET("/api/v1/auth/me")),
    enabled: hasToken,
    retry: false,
    staleTime: 60_000,
  });

  const login = useCallback(
    async ({ tenantSlug, email, password }: LoginParams) => {
      authCookies.setTenantSlug(tenantSlug);
      // Login isn't in the openapi-fetch client's auth flow yet (no token to
      // attach), and needs the X-Tenant-Slug header the client middleware
      // already reads from the cookie we just set — a plain fetch avoids a
      // chicken-and-egg dependency on the client being "ready".
      const res = await fetch(`${API_BASE_URL}/api/v1/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-Tenant-Slug": tenantSlug },
        body: JSON.stringify({ email, password }),
      });
      const body = await res.json();
      if (!res.ok) {
        const { parseApiError } = await import("@/lib/api/errors");
        throw parseApiError(res.status, body);
      }
      authCookies.setTokens(body.access_token, body.refresh_token);
      setHasToken(true);
      await queryClient.invalidateQueries({ queryKey: ME_QUERY_KEY });
      await queryClient.refetchQueries({ queryKey: ME_QUERY_KEY });
    },
    [queryClient],
  );

  const logout = useCallback(() => {
    authCookies.clearAll();
    setHasToken(false);
    queryClient.setQueryData(ME_QUERY_KEY, undefined);
    queryClient.clear();
    router.push("/login");
  }, [queryClient, router]);

  const can = useCallback(
    (code: PermissionCode) => hasPermission(meQuery.data?.permissions, meQuery.data?.is_superuser, code),
    [meQuery.data],
  );

  const value = useMemo<AuthContextValue>(
    () => ({
      user: meQuery.data,
      isLoading: hasToken && meQuery.isLoading,
      isAuthenticated: !!meQuery.data,
      login,
      logout,
      can,
    }),
    [meQuery.data, meQuery.isLoading, hasToken, login, logout, can],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
