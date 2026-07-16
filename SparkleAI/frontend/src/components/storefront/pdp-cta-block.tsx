"use client";

import { Heart, Sparkles, ShoppingBag } from "lucide-react";
import { toast } from "sonner";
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

  function handleAddToCart() {
    cart.addItem({
      productId: product.id,
      sku: product.sku,
      name: product.name,
      price: product.price,
      currency: product.currency,
      thumbnailUrl: product.thumbnail_url,
    });
    toast.success(`${product.name} added to your bag`);
  }

  function handleToggleWishlist() {
    wishlist.toggle(product.id);
    toast(wishlisted ? "Removed from wishlist" : "Saved to your wishlist");
  }

  return (
    <div className={cn("flex gap-3", compact ? "items-center" : "flex-col sm:flex-row")}>
      <Button
        size="lg"
        className="flex-1 gap-2"
        onClick={() => tryOn.open({ productId: product.id, name: product.name, category: product.category })}
      >
        <Sparkles className="size-4" /> Try it on
      </Button>
      <Button size="lg" variant="outline" className="flex-1 gap-2" onClick={handleAddToCart}>
        <ShoppingBag className="size-4" /> Add to bag
      </Button>
      {!compact && (
        <Button size="lg" variant="ghost" className="gap-2" onClick={handleToggleWishlist}>
          <Heart className={cn("size-4 transition-transform", wishlisted && "scale-110 fill-gold-deep text-gold-deep")} />
          {wishlisted ? "Saved" : "Save"}
        </Button>
      )}
    </div>
  );
}
