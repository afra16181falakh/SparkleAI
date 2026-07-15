"use client";

import { Hero } from "@/components/storefront/hero";
import { CategoryGrid } from "@/components/storefront/category-grid";
import { ProductRail } from "@/components/storefront/product-rail";
import { GiftingBanner } from "@/components/storefront/gifting-banner";
import { TrustStrip } from "@/components/storefront/trust-strip";
import { TryOnCtaBlock } from "@/components/storefront/tryon-cta-block";
import { FindInStore } from "@/components/storefront/find-in-store";
import { useStorefrontProducts } from "@/hooks/use-storefront";

export default function StorefrontHomePage() {
  const newArrivals = useStorefrontProducts({ sortBy: "created_at", sortDir: "desc", pageSize: 8 });
  const featured = useStorefrontProducts({ sortBy: "price", sortDir: "desc", pageSize: 4 });

  return (
    <>
      <Hero />
      <CategoryGrid />
      <ProductRail title="New Arrivals" subtitle="Fresh from the workshop" viewAllHref="/collections" query={newArrivals} />
      <TryOnCtaBlock />
      <ProductRail title="Featured Collections" subtitle="Our most coveted pieces" viewAllHref="/collections" query={featured} />
      <GiftingBanner />
      <TrustStrip />
      <FindInStore />
    </>
  );
}
