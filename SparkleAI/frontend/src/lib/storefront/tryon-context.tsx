"use client";

import { createContext, useContext, useMemo, useState } from "react";

export interface TryOnTarget {
  productId: string;
  name: string;
  category: string;
}

interface TryOnContextValue {
  target: TryOnTarget | null;
  isOpen: boolean;
  open: (target: TryOnTarget) => void;
  close: () => void;
}

const TryOnContext = createContext<TryOnContextValue | null>(null);

export function TryOnProvider({ children }: { children: React.ReactNode }) {
  const [target, setTarget] = useState<TryOnTarget | null>(null);
  const [isOpen, setIsOpen] = useState(false);

  const value = useMemo<TryOnContextValue>(
    () => ({
      target,
      isOpen,
      open: (t) => {
        setTarget(t);
        setIsOpen(true);
      },
      close: () => setIsOpen(false),
    }),
    [target, isOpen],
  );

  return <TryOnContext.Provider value={value}>{children}</TryOnContext.Provider>;
}

export function useTryOn(): TryOnContextValue {
  const ctx = useContext(TryOnContext);
  if (!ctx) throw new Error("useTryOn must be used within TryOnProvider");
  return ctx;
}
