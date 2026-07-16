/**
 * DEMO-ONLY MOCK CATALOG — not backend data.
 *
 * The real backend (backend/scripts/seed_data.py) only seeds a demo tenant
 * + admin user, no products — so a fresh install has an empty storefront
 * catalog. This file exists purely so the storefront looks populated for a
 * demo/screenshot. It is NOT wired into any backend call; the storefront
 * hooks (hooks/use-storefront.ts) fall back to this array only when the
 * real API returns zero matching products, and every consumer of that data
 * still goes through the same real ProductOut type — nothing about the
 * real integration (products actually created via the admin console) is
 * bypassed or faked.
 *
 * Images: Unsplash, free-to-use under the Unsplash License (no attribution
 * required). Not real product photography for any brand.
 */
import type { components } from "@/lib/api/schema";

type Product = components["schemas"]["ProductOut"];

const MOCK_TENANT_ID = "00000000-0000-0000-0000-000000000000";
const now = new Date().toISOString();

function img(id: string): string {
  return `https://images.unsplash.com/photo-${id}?w=900&q=80&auto=format&fit=crop`;
}

function mockProduct(overrides: Partial<Product> & Pick<Product, "id" | "sku" | "name" | "category" | "price" | "thumbnail_url">): Product {
  return {
    tenant_id: MOCK_TENANT_ID,
    currency: "USD",
    status: "active",
    description: null,
    created_at: now,
    updated_at: now,
    ...overrides,
  };
}

export const MOCK_CATALOG: Product[] = [
  mockProduct({
    id: "mock-necklace-1",
    sku: "MOCK-NK-001",
    name: "Ivory Bloom Diamond Necklace",
    category: "necklace",
    price: "2450.00",
    description: "A radiant floral-inspired necklace, hand-set with brilliant-cut stones.",
    thumbnail_url: img("1515562141207-7a88fb7ce338"),
  }),
  mockProduct({
    id: "mock-necklace-2",
    sku: "MOCK-NK-002",
    name: "Champagne Halo Pendant",
    category: "necklace",
    price: "1180.00",
    description: "A delicate solitaire pendant on a fine chain, for everyday elegance.",
    thumbnail_url: img("1611591437281-460bfbe1220a"),
  }),
  mockProduct({
    id: "mock-earring-1",
    sku: "MOCK-ER-001",
    name: "Gilded Drop Earrings",
    category: "earring",
    price: "890.00",
    description: "Statement drop earrings finished in warm gold tones.",
    thumbnail_url: img("1603561591411-07134e71a2a9"),
  }),
  mockProduct({
    id: "mock-earring-2",
    sku: "MOCK-ER-002",
    name: "Champagne Stud Earrings",
    category: "earring",
    price: "540.00",
    description: "Classic studs with a soft champagne sparkle, made for daily wear.",
    thumbnail_url: img("1599643478518-a784e5dc4c8f"),
  }),
  mockProduct({
    id: "mock-ring-1",
    sku: "MOCK-RG-001",
    name: "Brown Gold Halo Ring",
    category: "ring",
    price: "3200.00",
    description: "A halo-set centerpiece ring in warm gold, designed to catch the light.",
    thumbnail_url: img("1535632066927-ab7c9ab60908"),
  }),
  mockProduct({
    id: "mock-ring-2",
    sku: "MOCK-RG-002",
    name: "Ivory Solitaire Ring",
    category: "ring",
    price: "2750.00",
    description: "A timeless solitaire setting, polished to a mirror finish.",
    thumbnail_url: img("1573408301185-9146fe634ad0"),
  }),
  mockProduct({
    id: "mock-bracelet-1",
    sku: "MOCK-BR-001",
    name: "Gold Link Bracelet",
    category: "bracelet",
    price: "760.00",
    description: "A substantial link bracelet in polished gold-tone metal.",
    thumbnail_url: img("1506630448388-4e683c67ddb0"),
  }),
  mockProduct({
    id: "mock-bracelet-2",
    sku: "MOCK-BR-002",
    name: "Champagne Tennis Bracelet",
    category: "bracelet",
    price: "1640.00",
    description: "A continuous line of brilliant stones in a classic tennis setting.",
    thumbnail_url: img("1611085583191-a3b181a88401"),
  }),
];

export function isMockProductId(id: string): boolean {
  return id.startsWith("mock-");
}

export function filterMockCatalog(opts: {
  category?: string;
  search?: string;
  sortBy?: "created_at" | "name" | "price" | "sku";
  sortDir?: "asc" | "desc";
}): Product[] {
  let items = [...MOCK_CATALOG];
  if (opts.category) items = items.filter((p) => p.category === opts.category);
  if (opts.search) {
    const q = opts.search.toLowerCase();
    items = items.filter((p) => p.name.toLowerCase().includes(q) || p.sku.toLowerCase().includes(q));
  }
  const sortBy = opts.sortBy ?? "created_at";
  const sortDir = opts.sortDir ?? "desc";
  items.sort((a, b) => {
    let cmp = 0;
    if (sortBy === "price") cmp = Number(a.price) - Number(b.price);
    else if (sortBy === "name") cmp = a.name.localeCompare(b.name);
    else if (sortBy === "sku") cmp = a.sku.localeCompare(b.sku);
    return sortDir === "asc" ? cmp : -cmp;
  });
  return items;
}
