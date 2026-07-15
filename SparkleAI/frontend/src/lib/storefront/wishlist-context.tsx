"use client";

/**
 * LOCAL-ONLY, TEMPORARY: no wishlist entity exists on the backend. Browser
 * localStorage only — clearing site data loses it, and it isn't shared
 * across devices. Flagged here (and in INTEGRATION_NOTES.md) rather than
 * quietly pretending this is a real synced feature.
 */

import { createContext, useContext, useEffect, useMemo, useState } from "react";

interface WishlistContextValue {
  productIds: Set<string>;
  isWishlisted: (productId: string) => boolean;
  toggle: (productId: string) => void;
}

const WishlistContext = createContext<WishlistContextValue | null>(null);
const STORAGE_KEY = "sparkleai_storefront_wishlist_local_only";

export function WishlistProvider({ children }: { children: React.ReactNode }) {
  const [productIds, setProductIds] = useState<Set<string>>(new Set());

  useEffect(() => {
    // Same deliberate mount-only localStorage hydration as CartProvider —
    // see the comment there for why this can't be a lazy useState
    // initializer instead.
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      // eslint-disable-next-line react-hooks/set-state-in-effect
      if (raw) setProductIds(new Set(JSON.parse(raw)));
    } catch {
      // ignore
    }
  }, []);

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify([...productIds]));
    } catch {
      // ignore
    }
  }, [productIds]);

  const value = useMemo<WishlistContextValue>(
    () => ({
      productIds,
      isWishlisted: (productId) => productIds.has(productId),
      toggle: (productId) =>
        setProductIds((prev) => {
          const next = new Set(prev);
          if (next.has(productId)) next.delete(productId);
          else next.add(productId);
          return next;
        }),
    }),
    [productIds],
  );

  return <WishlistContext.Provider value={value}>{children}</WishlistContext.Provider>;
}

export function useWishlist(): WishlistContextValue {
  const ctx = useContext(WishlistContext);
  if (!ctx) throw new Error("useWishlist must be used within WishlistProvider");
  return ctx;
}
