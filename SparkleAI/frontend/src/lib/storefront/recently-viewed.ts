"use client";

/**
 * Local-only (localStorage), no backend concept of "recently viewed". Tracks
 * up to 8 product ids, most-recent-first.
 */
import { useEffect, useState } from "react";

const STORAGE_KEY = "sparkleai_storefront_recently_viewed_local_only";
const MAX_ITEMS = 8;

export function recordRecentlyViewed(productId: string) {
  if (typeof window === "undefined") return;
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    const ids: string[] = raw ? JSON.parse(raw) : [];
    const next = [productId, ...ids.filter((id) => id !== productId)].slice(0, MAX_ITEMS);
    localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
  } catch {
    // ignore
  }
}

export function useRecentlyViewed(excludeId?: string): string[] {
  const [ids, setIds] = useState<string[]>([]);

  useEffect(() => {
    // mount-only localStorage hydration, see cart-context.tsx for why
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      // eslint-disable-next-line react-hooks/set-state-in-effect
      if (raw) setIds(JSON.parse(raw));
    } catch {
      // ignore
    }
  }, []);

  return ids.filter((id) => id !== excludeId);
}
