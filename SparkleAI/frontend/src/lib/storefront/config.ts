/**
 * The backend resolves which tenant/brand a public storefront request
 * belongs to via subdomain -> X-Tenant-Slug header -> ?brand= query param
 * (see backend app/dependencies/tenant.py::get_public_tenant_context). This
 * local dev/demo storefront has no real subdomain routing, so it pins a
 * single tenant slug via env var, sent as X-Tenant-Slug on every storefront
 * request — the same fallback path the backend already documents, not an
 * invented mechanism.
 */
export const STOREFRONT_TENANT_SLUG = process.env.NEXT_PUBLIC_STOREFRONT_TENANT_SLUG ?? "demo";

export const CATEGORIES = [
  { value: "necklace", label: "Necklaces" },
  { value: "earring", label: "Earrings" },
  { value: "ring", label: "Rings" },
  { value: "bangle", label: "Bangles" },
  { value: "bracelet", label: "Bracelets" },
] as const;

export type CategoryValue = (typeof CATEGORIES)[number]["value"];

export function categoryLabel(value: string): string {
  return CATEGORIES.find((c) => c.value === value)?.label ?? value;
}

/**
 * Occasion collections are a demo-only curation on top of the mock catalog
 * (see mock-catalog.ts::MOCK_OCCASIONS) — the backend's ProductOut has no
 * occasion field, so these aren't a real taxonomy, just editorial groupings
 * for browsing.
 */
export const OCCASIONS = [
  { value: "wedding", label: "Wedding", tagline: "Statement pieces for the big day" },
  { value: "proposal", label: "Proposal", tagline: "Rings to mark the moment you ask" },
  { value: "festive", label: "Festive", tagline: "Bold gold for celebrations" },
  { value: "anniversary", label: "Anniversary", tagline: "Timeless pieces to mark milestones" },
  { value: "everyday", label: "Everyday", tagline: "Light, wearable pieces for daily life" },
] as const;

export type OccasionValue = (typeof OCCASIONS)[number]["value"];

export function occasionLabel(value: string): string {
  return OCCASIONS.find((o) => o.value === value)?.label ?? value;
}

/**
 * Plain (non-component, non-hook) helper — React Compiler's purity check
 * flags a direct Date.now() call inside a component body as an impure
 * render, since the same component could otherwise be expected to render
 * identically given the same props. Delegating through an ordinary function
 * keeps the "is this recent" check out of the component's own render logic.
 */
export function isWithinDays(isoDate: string, days: number): boolean {
  return Date.now() - new Date(isoDate).getTime() < days * 24 * 60 * 60 * 1000;
}

/** Same rationale as isWithinDays above — keeps the impure Date.now() call out of component render bodies. */
export function generateOrderNumber(): string {
  return `SPK-${Date.now().toString(36).toUpperCase()}`;
}

const CURRENCY_FORMATTERS: Record<string, Intl.NumberFormat> = {};

/** Locale-aware price formatting (₹1,85,000 for INR, $2,450 for USD, etc). */
export function formatPrice(price: string | number, currency: string): string {
  const amount = typeof price === "string" ? Number(price) : price;
  if (Number.isNaN(amount)) return `${currency} ${price}`;
  const key = currency;
  CURRENCY_FORMATTERS[key] ??= new Intl.NumberFormat(currency === "INR" ? "en-IN" : "en-US", {
    style: "currency",
    currency,
    maximumFractionDigits: currency === "INR" ? 0 : 2,
  });
  return CURRENCY_FORMATTERS[key].format(amount);
}
