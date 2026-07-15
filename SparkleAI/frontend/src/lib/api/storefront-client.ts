import createClient, { type Middleware } from "openapi-fetch";
import type { paths } from "./schema";
import { STOREFRONT_TENANT_SLUG } from "@/lib/storefront/config";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8001";

/**
 * A deliberately separate client from lib/api/client.ts. That client is for
 * the authenticated admin console and attaches whatever tenant an admin is
 * logged into via a cookie — reusing it here would leak an admin's tenant
 * into storefront browsing (or vice versa) if both are open in the same
 * browser. Every endpoint this client calls is genuinely public/
 * unauthenticated backend-side (storefront catalog, try-on start/end,
 * analytics ingest) — no token handling needed at all.
 */
const tenantMiddleware: Middleware = {
  async onRequest({ request }) {
    request.headers.set("X-Tenant-Slug", STOREFRONT_TENANT_SLUG);
    return request;
  },
};

export const storefrontApiClient = createClient<paths>({ baseUrl: API_BASE_URL });
storefrontApiClient.use(tenantMiddleware);
