"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Heart, Menu, Search, ShoppingBag, Minus, Plus, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  Sheet,
  SheetContent,
  SheetHeader,
  SheetTitle,
  SheetFooter,
} from "@/components/ui/sheet";
import { CATEGORIES, formatPrice } from "@/lib/storefront/config";
import { useCart } from "@/lib/storefront/cart-context";
import { useWishlist } from "@/lib/storefront/wishlist-context";
import { cn } from "@/lib/utils";

export function Header() {
  const [mobileOpen, setMobileOpen] = useState(false);
  const [cartOpen, setCartOpen] = useState(false);
  const [searchValue, setSearchValue] = useState("");
  const router = useRouter();
  const cart = useCart();
  const wishlist = useWishlist();

  function submitSearch(e: React.FormEvent) {
    e.preventDefault();
    router.push(searchValue.trim() ? `/collections?q=${encodeURIComponent(searchValue.trim())}` : "/collections");
    setMobileOpen(false);
  }

  const subtotal = cart.items.reduce((sum, i) => sum + Number(i.price) * i.quantity, 0);
  const currency = cart.items[0]?.currency ?? "INR";

  return (
    <header className="sticky top-0 z-40 border-b border-border/70 bg-background/95 backdrop-blur-sm">
      <div className="mx-auto flex h-16 max-w-7xl items-center gap-4 px-4 sm:px-6 lg:px-8">
        <button
          className="-ml-2 flex size-9 items-center justify-center rounded-md md:hidden"
          onClick={() => setMobileOpen(true)}
          aria-label="Open menu"
        >
          <Menu className="size-5" />
        </button>

        <Link href="/" className="font-display text-2xl font-semibold tracking-wide text-brown-deep shrink-0">
          SparkleAI
        </Link>

        <nav className="ml-6 hidden flex-1 items-center gap-6 text-sm font-medium text-foreground/80 md:flex">
          {CATEGORIES.map((c) => (
            <Link key={c.value} href={`/collections/${c.value}`} className="transition-colors hover:text-gold-deep">
              {c.label}
            </Link>
          ))}
          <Link href="/collections" className="transition-colors hover:text-gold-deep">
            All Collections
          </Link>
          <Link href="/occasions" className="transition-colors hover:text-gold-deep">
            Occasions
          </Link>
        </nav>

        <form onSubmit={submitSearch} className="ml-auto hidden max-w-56 flex-1 items-center gap-2 sm:flex">
          <div className="relative w-full">
            <Search className="pointer-events-none absolute left-2.5 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />
            <Input
              value={searchValue}
              onChange={(e) => setSearchValue(e.target.value)}
              placeholder="Search jewelry"
              className="pl-8"
            />
          </div>
        </form>

        <div className="ml-auto flex items-center gap-1 sm:ml-0">
          <Button variant="ghost" size="icon" className="relative" render={<Link href="/wishlist" />}>
            <Heart className="size-5" />
            {wishlist.productIds.size > 0 && (
              <span className="absolute -right-0.5 -top-0.5 flex size-4 items-center justify-center rounded-full bg-gold-deep text-[10px] font-semibold text-ivory">
                {wishlist.productIds.size}
              </span>
            )}
          </Button>
          <Button variant="ghost" size="icon" className="relative" onClick={() => setCartOpen(true)}>
            <ShoppingBag className="size-5" />
            {cart.itemCount > 0 && (
              <span className="absolute -right-0.5 -top-0.5 flex size-4 items-center justify-center rounded-full bg-gold-deep text-[10px] font-semibold text-ivory">
                {cart.itemCount}
              </span>
            )}
          </Button>
        </div>
      </div>

      {/* Mobile slide-out nav */}
      <Sheet open={mobileOpen} onOpenChange={setMobileOpen}>
        <SheetContent side="left" className="w-4/5">
          <SheetHeader>
            <SheetTitle className="font-display text-xl">SparkleAI</SheetTitle>
          </SheetHeader>
          <form onSubmit={submitSearch} className="px-4">
            <div className="relative">
              <Search className="pointer-events-none absolute left-2.5 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />
              <Input
                value={searchValue}
                onChange={(e) => setSearchValue(e.target.value)}
                placeholder="Search jewelry"
                className="pl-8"
              />
            </div>
          </form>
          <nav className="flex flex-col gap-1 px-2">
            {CATEGORIES.map((c) => (
              <Link
                key={c.value}
                href={`/collections/${c.value}`}
                className="rounded-md px-3 py-3 text-base font-medium transition-colors hover:bg-secondary"
                onClick={() => setMobileOpen(false)}
              >
                {c.label}
              </Link>
            ))}
            <Link
              href="/collections"
              className="rounded-md px-3 py-3 text-base font-medium transition-colors hover:bg-secondary"
              onClick={() => setMobileOpen(false)}
            >
              All Collections
            </Link>
            <Link
              href="/occasions"
              className="rounded-md px-3 py-3 text-base font-medium transition-colors hover:bg-secondary"
              onClick={() => setMobileOpen(false)}
            >
              Occasions
            </Link>
            <Link
              href="/wishlist"
              className="rounded-md px-3 py-3 text-base font-medium transition-colors hover:bg-secondary"
              onClick={() => setMobileOpen(false)}
            >
              Wishlist
            </Link>
          </nav>
        </SheetContent>
      </Sheet>

      {/* Cart drawer — local-only, see lib/storefront/cart-context.tsx */}
      <Sheet open={cartOpen} onOpenChange={setCartOpen}>
        <SheetContent side="right">
          <SheetHeader>
            <SheetTitle className="font-display text-xl">Your bag</SheetTitle>
          </SheetHeader>
          <div className="flex-1 overflow-y-auto px-4">
            {cart.items.length === 0 ? (
              <p className="pt-8 text-center text-sm text-muted-foreground">Your bag is empty.</p>
            ) : (
              <ul className="flex flex-col gap-4">
                {cart.items.map((item) => (
                  <li key={item.productId} className="flex gap-3 border-b border-border/60 pb-4">
                    <div className="flex size-16 shrink-0 items-center justify-center rounded-md bg-secondary/60 text-xs text-muted-foreground">
                      {item.thumbnailUrl ? (
                        // eslint-disable-next-line @next/next/no-img-element
                        <img src={item.thumbnailUrl} alt={item.name} className="size-full rounded-md object-cover" />
                      ) : (
                        "No image"
                      )}
                    </div>
                    <div className="flex flex-1 flex-col gap-1">
                      <div className="flex items-start justify-between gap-2">
                        <p className="text-sm font-medium">{item.name}</p>
                        <button onClick={() => cart.removeItem(item.productId)} aria-label="Remove">
                          <X className="size-3.5 text-muted-foreground" />
                        </button>
                      </div>
                      <p className="text-sm text-muted-foreground">
                        {formatPrice(item.price, item.currency)}
                      </p>
                      <div className="flex items-center gap-2">
                        <button
                          className="flex size-6 items-center justify-center rounded-full border border-border"
                          onClick={() => cart.updateQuantity(item.productId, item.quantity - 1)}
                        >
                          <Minus className="size-3" />
                        </button>
                        <span className="w-4 text-center text-sm">{item.quantity}</span>
                        <button
                          className="flex size-6 items-center justify-center rounded-full border border-border"
                          onClick={() => cart.updateQuantity(item.productId, item.quantity + 1)}
                        >
                          <Plus className="size-3" />
                        </button>
                      </div>
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </div>
          <SheetFooter className={cn(cart.items.length === 0 && "hidden")}>
            <div className="flex items-center justify-between text-sm font-medium">
              <span>Subtotal</span>
              <span>{formatPrice(subtotal, currency)}</span>
            </div>
            <Button
              className="w-full"
              render={
                <Link href="/checkout" onClick={() => setCartOpen(false)}>
                  Proceed to checkout
                </Link>
              }
            />
          </SheetFooter>
        </SheetContent>
      </Sheet>
    </header>
  );
}
