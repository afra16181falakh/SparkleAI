"use client";

import Link from "next/link";
import { Heart } from "lucide-react";
import { ProductCard } from "@/components/storefront/product-card";
import { Skeleton } from "@/components/ui/skeleton";
import { Button } from "@/components/ui/button";
import { useWishlist } from "@/lib/storefront/wishlist-context";
import { useStorefrontProducts } from "@/hooks/use-storefront";

/**
 * There's no "fetch products by id list" endpoint, so this pragmatically
 * pulls one page of the catalog and filters client-side by the locally
 * saved wishlist ids. Fine at MVP/demo catalog sizes; would need a real
 * batch-lookup endpoint (or per-id fetches) to scale to a large catalog.
 */
export default function WishlistPage() {
  const wishlist = useWishlist();
  const products = useStorefrontProducts({ pageSize: 100 });
  const items = products.data?.items.filter((p) => wishlist.isWishlisted(p.id)) ?? [];

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
      <h1 className="font-display text-3xl font-semibold text-brown-deep sm:text-4xl">Your Wishlist</h1>
      <p className="mt-1 text-sm text-muted-foreground">Saved on this device only.</p>

      <div className="mt-8">
        {products.isLoading && (
          <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-4">
            {Array.from({ length: 4 }).map((_, i) => (
              <Skeleton key={i} className="aspect-[4/5] w-full rounded-lg" />
            ))}
          </div>
        )}

        {!products.isLoading && items.length === 0 && (
          <div className="flex flex-col items-center gap-3 py-20 text-center">
            <Heart className="size-10 text-muted-foreground/50" />
            <p className="font-medium text-brown-deep">Nothing saved yet</p>
            <p className="text-sm text-muted-foreground">Tap the heart on any piece to save it here.</p>
            <Button className="mt-2" render={<Link href="/collections">Browse the collection</Link>} />
          </div>
        )}

        {items.length > 0 && (
          <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-4">
            {items.map((product) => (
              <ProductCard key={product.id} product={product} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
