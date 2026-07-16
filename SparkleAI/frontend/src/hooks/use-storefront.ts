import { useQuery, useMutation } from "@tanstack/react-query";
import { storefrontApiClient } from "@/lib/api/storefront-client";
import { unwrap } from "@/lib/api/unwrap";
import { MOCK_CATALOG, filterMockCatalog, isMockProductId } from "@/lib/storefront/mock-catalog";
import { isAppError } from "@/lib/api/errors";
import type { components } from "@/lib/api/schema";

type EventType = components["schemas"]["AnalyticsEventIngestRequest"]["event_type"];
type ProductCategory = components["schemas"]["ProductOut"]["category"];

export interface ProductFilters {
  category?: ProductCategory;
  search?: string;
  sortBy?: "created_at" | "name" | "price" | "sku";
  sortDir?: "asc" | "desc";
  page?: number;
  pageSize?: number;
}

export function useStorefrontProducts(filters: ProductFilters = {}) {
  const { category, search, sortBy = "created_at", sortDir = "desc", page = 1, pageSize = 24 } = filters;
  return useQuery({
    queryKey: ["storefront", "products", { category, search, sortBy, sortDir, page, pageSize }],
    queryFn: async () => {
      const result = unwrap(
        await storefrontApiClient.GET("/api/v1/storefront/products", {
          params: {
            query: { category, search, sort_by: sortBy, sort_dir: sortDir, page, page_size: pageSize },
          },
        }),
      );
      // DEMO FALLBACK: real catalog is empty (fresh installs seed no
      // products — see mock-catalog.ts) — fill in with mock data rather
      // than showing an empty storefront. Never overrides a real, non-empty
      // catalog.
      if (result.total === 0) {
        const items = filterMockCatalog({ category, search, sortBy, sortDir });
        return { items, total: items.length, page: 1, page_size: pageSize };
      }
      return result;
    },
  });
}

/**
 * No batch "products by id list" endpoint exists — pragmatically pulls one
 * page of the catalog and filters client-side. Shared by the wishlist and
 * recently-viewed rail. Fine at demo/MVP catalog sizes.
 */
export function useStorefrontProductsByIds(ids: string[]) {
  const query = useStorefrontProducts({ pageSize: 100 });
  const items = query.data?.items.filter((p) => ids.includes(p.id)) ?? [];
  const ordered = ids.map((id) => items.find((p) => p.id === id)).filter((p): p is NonNullable<typeof p> => !!p);
  return { ...query, data: query.data ? { ...query.data, items: ordered } : undefined };
}

export function useStorefrontProduct(productId: string | undefined) {
  return useQuery({
    queryKey: ["storefront", "product", productId],
    queryFn: async () => {
      if (productId && isMockProductId(productId)) {
        const mock = MOCK_CATALOG.find((p) => p.id === productId);
        if (mock) return mock;
        throw { status: 404, code: "not_found", message: "Product not found" };
      }
      try {
        return unwrap(
          await storefrontApiClient.GET("/api/v1/storefront/products/{product_id}", {
            params: { path: { product_id: productId! } },
          }),
        );
      } catch (err) {
        // DEMO FALLBACK: id genuinely not in the real catalog — could still
        // be a mock id reached via a stale link. Real 404s on real ids
        // still propagate.
        const mock = MOCK_CATALOG.find((p) => p.id === productId);
        if (mock && isAppError(err) && err.status === 404) return mock;
        throw err;
      }
    },
    enabled: !!productId,
  });
}

export function useStorefrontProductAssets(productId: string | undefined) {
  return useQuery({
    queryKey: ["storefront", "product-assets", productId],
    queryFn: async () => {
      // Mock products have no real backend id, so there's nothing to fetch
      // assets for — the try-on modal already handles an empty asset list
      // gracefully (its "no try-on model uploaded yet" state).
      if (productId && isMockProductId(productId)) {
        return { items: [], total: 0, page: 1, page_size: 20 };
      }
      return unwrap(
        await storefrontApiClient.GET("/api/v1/storefront/products/{product_id}/assets", {
          params: { path: { product_id: productId! }, query: { page: 1, page_size: 20 } },
        }),
      );
    },
    enabled: !!productId,
  });
}

/**
 * Fire-and-forget analytics ingestion. Deliberately swallows failures —
 * a dropped analytics event should never block or error out the shopper's
 * actual browsing/try-on flow. This is what feeds the admin funnel/overview
 * reports (they read off analytics_events, not off page views), so calling
 * this at the right moments is how storefront activity becomes visible
 * there — it isn't automatic.
 */
export function trackEvent(
  eventType: EventType,
  opts: { productId?: string; assetId?: string; sessionId?: string; payload?: Record<string, unknown> } = {},
) {
  storefrontApiClient
    .POST("/api/v1/analytics/events", {
      body: {
        event_type: eventType,
        product_id: opts.productId,
        asset_id: opts.assetId,
        session_id: opts.sessionId,
        // The backend accepts genuinely arbitrary JSON here (payload: dict
        // in the Pydantic schema) — openapi-typescript just generates an
        // overly narrow `Record<string, never>` for untyped free-form JSONB
        // fields. The cast reflects the real, looser runtime contract.
        payload: (opts.payload ?? {}) as Record<string, never>,
        occurred_at: new Date().toISOString(),
      },
    })
    .catch(() => {
      // best-effort telemetry only
    });
}

export function useStartTryonSession() {
  return useMutation({
    mutationFn: async (params: { productId?: string; deviceType?: string; browser?: string }) => {
      const session = unwrap(
        await storefrontApiClient.POST("/api/v1/tryon/sessions", {
          body: {
            product_id: params.productId,
            device_type: params.deviceType,
            browser: params.browser,
          },
        }),
      );
      trackEvent("tryon_started", { productId: params.productId, sessionId: session.id });
      return session;
    },
  });
}

export function useEndTryonSession() {
  return useMutation({
    mutationFn: async (params: { sessionToken: string; productId?: string; sessionId?: string }) => {
      const session = unwrap(
        await storefrontApiClient.PATCH("/api/v1/tryon/sessions/{session_token}/end", {
          params: { path: { session_token: params.sessionToken } },
        }),
      );
      trackEvent("tryon_ended", { productId: params.productId, sessionId: params.sessionId });
      return session;
    },
  });
}
