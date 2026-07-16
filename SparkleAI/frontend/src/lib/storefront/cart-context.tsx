"use client";

/**
 * LOCAL-ONLY, TEMPORARY: there is no cart/order backend entity in this
 * project (confirmed against the backend's OpenAPI schema — no /cart,
 * /orders, or /checkout routes exist). This is browser-local state
 * (localStorage) so the shopping UX feels complete for a demo, not a real
 * commerce backend integration. The one real thing that happens on "Add to
 * cart" is a genuine `add_to_cart` analytics event (that event type is
 * modeled server-side — see backend app/utils/enums.py::EventType — so the
 * admin funnel report can reflect real click-through even though the cart
 * itself doesn't persist anywhere but this browser).
 */

import { createContext, useContext, useEffect, useMemo, useState } from "react";
import { trackEvent } from "@/hooks/use-storefront";

export interface CartItem {
  productId: string;
  sku: string;
  name: string;
  price: string;
  currency: string;
  thumbnailUrl: string | null;
  quantity: number;
}

interface CartContextValue {
  items: CartItem[];
  itemCount: number;
  addItem: (item: Omit<CartItem, "quantity">) => void;
  removeItem: (productId: string) => void;
  updateQuantity: (productId: string, quantity: number) => void;
  clear: () => void;
}

const CartContext = createContext<CartContextValue | null>(null);
// Bump the "_v2" suffix whenever mock catalog data (names/prices/currency)
// changes shape — old localStorage entries cache a snapshot at add-time and
// would otherwise show stale names/prices (e.g. old USD prices) forever.
const STORAGE_KEY = "sparkleai_storefront_cart_local_only_v2";

export function CartProvider({ children }: { children: React.ReactNode }) {
  const [items, setItems] = useState<CartItem[]>([]);

  useEffect(() => {
    // Deliberate one-time mount-only hydration from localStorage, which
    // doesn't exist during SSR — initial render must match the server
    // (empty cart) to avoid a hydration mismatch, so this can't move into
    // a lazy useState initializer despite what the stricter
    // react-hooks/set-state-in-effect rule would prefer here.
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      // eslint-disable-next-line react-hooks/set-state-in-effect
      if (raw) setItems(JSON.parse(raw));
    } catch {
      // corrupt/unavailable storage — start with an empty cart
    }
  }, []);

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(items));
    } catch {
      // storage unavailable (private browsing, quota) — cart just won't persist
    }
  }, [items]);

  const value = useMemo<CartContextValue>(
    () => ({
      items,
      itemCount: items.reduce((sum, i) => sum + i.quantity, 0),
      addItem: (item) => {
        setItems((prev) => {
          const existing = prev.find((i) => i.productId === item.productId);
          if (existing) {
            return prev.map((i) => (i.productId === item.productId ? { ...i, quantity: i.quantity + 1 } : i));
          }
          return [...prev, { ...item, quantity: 1 }];
        });
        trackEvent("add_to_cart", { productId: item.productId, payload: { sku: item.sku } });
      },
      removeItem: (productId) => setItems((prev) => prev.filter((i) => i.productId !== productId)),
      updateQuantity: (productId, quantity) =>
        setItems((prev) =>
          quantity <= 0
            ? prev.filter((i) => i.productId !== productId)
            : prev.map((i) => (i.productId === productId ? { ...i, quantity } : i)),
        ),
      clear: () => setItems([]),
    }),
    [items],
  );

  return <CartContext.Provider value={value}>{children}</CartContext.Provider>;
}

export function useCart(): CartContextValue {
  const ctx = useContext(CartContext);
  if (!ctx) throw new Error("useCart must be used within CartProvider");
  return ctx;
}
