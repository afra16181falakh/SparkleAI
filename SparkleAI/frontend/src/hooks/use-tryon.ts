import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "@/lib/api/client";
import { unwrap } from "@/lib/api/unwrap";

export function useTryonSessions(filters: { page?: number; page_size?: number; product_id?: string } = {}) {
  return useQuery({
    queryKey: ["tryon-sessions", filters],
    queryFn: async () =>
      unwrap(await apiClient.GET("/api/v1/tryon/sessions", { params: { query: filters } })),
  });
}

/**
 * These call the *public* start/end endpoints (no auth — see
 * app/api/v1/endpoints/tryon_sessions.py). They're exposed here as an
 * internal testing/instrumentation layer per Phase 5 of the brief: there's
 * no real camera try-on UI yet, so this is what a future try-on widget (or
 * QA) would call to exercise the session lifecycle. Requires a tenant slug
 * since these are public/storefront-scoped, not JWT-scoped.
 */
export function useStartTryonSession() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (params: { tenantSlug: string; productId?: string }) =>
      unwrap(
        await apiClient.POST("/api/v1/tryon/sessions", {
          params: { header: { "X-Tenant-Slug": params.tenantSlug } },
          body: { product_id: params.productId },
        }),
      ),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["tryon-sessions"] });
    },
  });
}

export function useEndTryonSession() {
  const queryClient = useQueryClient();
  return useMutation({
    // Idempotent server-side (see backend TryonService.end_session) — a
    // repeated call for an already-ended session just returns it unchanged,
    // so callers don't need to guard against double-clicks themselves.
    mutationFn: async (params: { tenantSlug: string; sessionToken: string }) =>
      unwrap(
        await apiClient.PATCH("/api/v1/tryon/sessions/{session_token}/end", {
          params: {
            path: { session_token: params.sessionToken },
            header: { "X-Tenant-Slug": params.tenantSlug },
          },
        }),
      ),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["tryon-sessions"] });
    },
  });
}
