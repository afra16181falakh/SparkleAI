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
 * required). Not real product photography for any brand. Every image was
 * downloaded and visually checked to actually match its assigned category
 * before being wired in here — an earlier pass had label/image mismatches.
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
    currency: "INR",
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
    name: "Ivory Pearl Strand Necklace",
    category: "necklace",
    price: "68000",
    description: "A classic strand of lustrous pearls, finished with a jewelled clasp.",
    thumbnail_url: img("1515562141207-7a88fb7ce338"),
  }),
  mockProduct({
    id: "mock-necklace-2",
    sku: "MOCK-NK-002",
    name: "Layered Charm Necklace",
    category: "necklace",
    price: "42500",
    description: "Delicate layered chains with a crescent and gem-cut charm.",
    thumbnail_url: img("1599643478518-a784e5dc4c8f"),
  }),
  mockProduct({
    id: "mock-earring-1",
    sku: "MOCK-ER-001",
    name: "Emerald Drop Earrings",
    category: "earring",
    price: "89000",
    description: "Statement drop earrings with emerald-cut stone detailing.",
    thumbnail_url: img("1535632066927-ab7c9ab60908"),
  }),
  mockProduct({
    id: "mock-earring-2",
    sku: "MOCK-ER-002",
    name: "Gold Hoop Earrings",
    category: "earring",
    price: "28500",
    description: "Everyday hoops in polished gold-tone metal.",
    thumbnail_url: img("1600721391776-b5cd0e0048f9"),
  }),
  mockProduct({
    id: "mock-ring-1",
    sku: "MOCK-RG-001",
    name: "Rose Halo Cocktail Ring",
    category: "ring",
    price: "95000",
    description: "A rose-cut centre stone framed by a brilliant halo setting.",
    thumbnail_url: img("1603561591411-07134e71a2a9"),
  }),
  mockProduct({
    id: "mock-ring-2",
    sku: "MOCK-RG-002",
    name: "Gemstone Stack Ring Set",
    category: "ring",
    price: "54000",
    description: "Mixed gemstone rings designed to be stacked or worn alone.",
    thumbnail_url: img("1608042314453-ae338d80c427"),
  }),
  mockProduct({
    id: "mock-bangle-1",
    sku: "MOCK-BN-001",
    name: "Rose Gold Motif Bangle",
    category: "bangle",
    price: "76000",
    description: "A rigid bangle in rose gold with a repeating jewelled motif.",
    thumbnail_url: img("1611591437281-460bfbe1220a"),
  }),
  mockProduct({
    id: "mock-bracelet-1",
    sku: "MOCK-BR-001",
    name: "Diamond Tennis Bracelet",
    category: "bracelet",
    price: "112000",
    description: "A continuous line of brilliant stones in a classic tennis setting.",
    thumbnail_url: img("1506630448388-4e683c67ddb0"),
  }),
  mockProduct({
    id: "mock-ring-3",
    sku: "MOCK-RG-003",
    name: "Classic Solitaire Engagement Ring",
    category: "ring",
    price: "148000",
    description: "A single brilliant-cut diamond on a polished band — the timeless way to propose.",
    thumbnail_url: img("1564919783135-b9b75825aced"),
  }),
  mockProduct({
    id: "mock-ring-4",
    sku: "MOCK-RG-004",
    name: "Pave Halo Engagement Ring",
    category: "ring",
    price: "165000",
    description: "A round centre stone lifted by a pavé halo, cast in warm gold for a soft glow.",
    thumbnail_url: img("1640405172860-076f1ef62ea5"),
  }),
  mockProduct({
    id: "mock-ring-5",
    sku: "MOCK-RG-005",
    name: "Turquoise Statement Ring",
    category: "ring",
    price: "58000",
    description: "An oversized turquoise stone in an ornate gold-tone setting, built to be noticed.",
    thumbnail_url: img("1778759335316-72d5c55683d2"),
  }),
  mockProduct({
    id: "mock-necklace-3",
    sku: "MOCK-NK-003",
    name: "Bridal Necklace & Earring Set",
    category: "necklace",
    price: "185000",
    description: "A netted gold bridal set — necklace and matching drop earrings for wedding day layering.",
    thumbnail_url: img("1758995115682-1452a1a9e35b"),
  }),
  mockProduct({
    id: "mock-necklace-4",
    sku: "MOCK-NK-004",
    name: "Gold Rope Chain Necklace",
    category: "necklace",
    price: "72000",
    description: "A thick, twisted gold rope chain that carries its own weight as a standalone piece.",
    thumbnail_url: img("1585711715631-1e6bf224f092"),
  }),
  mockProduct({
    id: "mock-earring-3",
    sku: "MOCK-ER-003",
    name: "Rose Gold Interlock Hoops",
    category: "earring",
    price: "36500",
    description: "Sculptural rose gold hoops with a smooth, interlocking silhouette.",
    thumbnail_url: img("1655255114527-d0a834d9a774"),
  }),
  mockProduct({
    id: "mock-bangle-2",
    sku: "MOCK-BN-002",
    name: "Jewelled Gold Bangle Stack",
    category: "bangle",
    price: "134000",
    description: "A stack of textured, stone-studded bangles worn together for a bridal armful.",
    thumbnail_url: img("1611107683227-e9060eccd846"),
  }),
];

/**
 * Occasion tagging — editorial only (see OCCASIONS in config.ts), not a
 * backend field. Most pieces fit more than one occasion.
 */
export const MOCK_OCCASIONS: Record<string, string[]> = {
  "mock-necklace-1": ["wedding", "anniversary"],
  "mock-necklace-2": ["everyday", "festive"],
  "mock-necklace-3": ["wedding"],
  "mock-necklace-4": ["everyday", "festive"],
  "mock-earring-1": ["wedding", "festive"],
  "mock-earring-2": ["everyday"],
  "mock-earring-3": ["everyday", "festive"],
  "mock-ring-1": ["festive", "anniversary"],
  "mock-ring-2": ["everyday", "festive"],
  "mock-ring-3": ["proposal"],
  "mock-ring-4": ["proposal"],
  "mock-ring-5": ["festive"],
  "mock-bangle-1": ["wedding", "festive"],
  "mock-bangle-2": ["wedding", "festive"],
  "mock-bracelet-1": ["anniversary", "wedding"],
};

export function productsForOccasion(occasion: string): Product[] {
  return MOCK_CATALOG.filter((p) => MOCK_OCCASIONS[p.id]?.includes(occasion));
}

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
