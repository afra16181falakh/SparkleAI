"use client";

import { Heart, Sparkles, ShoppingBag } from "lucide-react";
import { Button } from "@/components/ui/button";
import { useCart } from "@/lib/storefront/cart-context";
import { useWishlist } from "@/lib/storefront/wishlist-context";
import { useTryOn } from "@/lib/storefront/tryon-context";
import { cn } from "@/lib/utils";
import type { components } from "@/lib/api/schema";

type Product = components["schemas"]["ProductOut"];

export function PdpCtaBlock({ product, compact = false }: { product: Product; compact?: boolean }) {
  const cart = useCart();
  const wishlist = useWishlist();
  const tryOn = useTryOn();
  const wishlisted = wishlist.isWishlisted(product.id);

  return (
    <div className={cn("flex gap-3", compact ? "items-center" : "flex-col sm:flex-row")}>
      <Button
        size="lg"
        className="flex-1 gap-2"
        onClick={() => tryOn.open({ productId: product.id, name: product.name, category: product.category })}
      >
        <Sparkles className="size-4" /> Try it on
      </Button>
      <Button
        size="lg"
        variant="outline"
        className="flex-1 gap-2"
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
      >
        <ShoppingBag className="size-4" /> Add to bag
      </Button>
      {!compact && (
        <Button size="lg" variant="ghost" className="gap-2" onClick={() => wishlist.toggle(product.id)}>
          <Heart className={cn("size-4", wishlisted && "fill-gold-deep text-gold-deep")} />
          {wishlisted ? "Saved" : "Save"}
        </Button>
      )}
    </div>
  );
}
