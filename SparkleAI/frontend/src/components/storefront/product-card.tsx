"use client";

import Link from "next/link";
import Image from "next/image";
import { Heart, Sparkles, ShoppingBag } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { useWishlist } from "@/lib/storefront/wishlist-context";
import { useCart } from "@/lib/storefront/cart-context";
import { useTryOn } from "@/lib/storefront/tryon-context";
import { categoryLabel, isWithinDays } from "@/lib/storefront/config";
import { cn } from "@/lib/utils";
import type { components } from "@/lib/api/schema";

type Product = components["schemas"]["ProductOut"];

const NEW_WINDOW_DAYS = 30;

export function ProductCard({ product }: { product: Product }) {
  const wishlist = useWishlist();
  const cart = useCart();
  const tryOn = useTryOn();

  const isNew = isWithinDays(product.created_at, NEW_WINDOW_DAYS);
  const wishlisted = wishlist.isWishlisted(product.id);

  return (
    <div className="group relative flex flex-col">
      <Link href={`/products/${product.id}`} className="relative block aspect-[4/5] overflow-hidden rounded-lg bg-champagne/50">
        {product.thumbnail_url ? (
          <Image
            src={product.thumbnail_url}
            alt={product.name}
            fill
            unoptimized
            className="object-cover transition-transform duration-500 group-hover:scale-105"
          />
        ) : (
          <div className="flex size-full items-center justify-center text-brown-deep/30">
            <Sparkles className="size-10" />
          </div>
        )}

        <div className="absolute left-2 top-2 flex flex-col gap-1">
          {isNew && <Badge className="bg-brown-deep text-ivory">New</Badge>}
        </div>

        <button
          onClick={(e) => {
            e.preventDefault();
            wishlist.toggle(product.id);
          }}
          aria-label="Toggle wishlist"
          className="absolute right-2 top-2 flex size-8 items-center justify-center rounded-full bg-background/90 shadow-sm transition-transform hover:scale-105"
        >
          <Heart className={cn("size-4", wishlisted ? "fill-gold-deep text-gold-deep" : "text-brown-deep")} />
        </button>

        <button
          onClick={(e) => {
            e.preventDefault();
            tryOn.open({ productId: product.id, name: product.name, category: product.category });
          }}
          className="absolute inset-x-2 bottom-2 flex items-center justify-center gap-1.5 rounded-md bg-background/95 py-2 text-xs font-medium opacity-0 shadow-sm transition-opacity duration-200 group-hover:opacity-100"
        >
          <Sparkles className="size-3.5 text-gold-deep" /> Try it on
        </button>
      </Link>

      <div className="flex flex-col gap-0.5 pt-3">
        <span className="text-xs uppercase tracking-wide text-muted-foreground">{categoryLabel(product.category)}</span>
        <Link href={`/products/${product.id}`} className="text-sm font-medium text-brown-deep hover:text-gold-deep">
          {product.name}
        </Link>
        <div className="mt-1 flex items-center justify-between">
          <span className="font-display text-base font-semibold">
            {product.currency} {product.price}
          </span>
          <button
            aria-label="Add to bag"
            onClick={() =>
              cart.addItem({
                productId: product.id,
                sku: product.sku,
                name: product.name,
                price: product.price,
                currency: product.currency,
                thumbnailUrl: product.thumbnail_url,
              })
            }
            className="flex size-7 items-center justify-center rounded-full border border-border text-brown-deep transition-colors hover:border-gold hover:text-gold-deep"
          >
            <ShoppingBag className="size-3.5" />
          </button>
        </div>
      </div>
    </div>
  );
}
