"use client";

import { use, useEffect } from "react";
import { notFound } from "next/navigation";
import { Truck, ShieldCheck, RefreshCw } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { Separator } from "@/components/ui/separator";
import { PdpGallery } from "@/components/storefront/pdp-gallery";
import { PdpCtaBlock } from "@/components/storefront/pdp-cta-block";
import { ProductRail } from "@/components/storefront/product-rail";
import { useStorefrontProduct, useStorefrontProductAssets, useStorefrontProducts, trackEvent } from "@/hooks/use-storefront";
import { categoryLabel } from "@/lib/storefront/config";
import { isAppError } from "@/lib/api/errors";

export default function ProductDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const product = useStorefrontProduct(id);
  const assets = useStorefrontProductAssets(id);
  const related = useStorefrontProducts({ category: product.data?.category, pageSize: 5 });

  useEffect(() => {
    if (product.data) trackEvent("product_viewed", { productId: product.data.id });
  }, [product.data]);

  if (product.isError && isAppError(product.error) && product.error.status === 404) {
    notFound();
  }

  if (product.isLoading) {
    return (
      <div className="mx-auto max-w-6xl px-4 py-10 sm:px-6 lg:px-8">
        <div className="grid gap-10 md:grid-cols-2">
          <Skeleton className="aspect-square w-full rounded-xl" />
          <div className="flex flex-col gap-4">
            <Skeleton className="h-6 w-1/3" />
            <Skeleton className="h-10 w-2/3" />
            <Skeleton className="h-24 w-full" />
          </div>
        </div>
      </div>
    );
  }

  if (product.isError || !product.data) {
    return (
      <div className="mx-auto max-w-6xl px-4 py-20 text-center">
        <p className="text-muted-foreground">Couldn&apos;t load this piece right now. Please try again shortly.</p>
      </div>
    );
  }

  const p = product.data;
  const galleryImages = [p.thumbnail_url, ...(assets.data?.items.map((a) => a.thumbnail_url) ?? [])].filter(
    (src): src is string => !!src,
  );
  const materialTags = assets.data?.items[0]?.material_tags ?? [];
  const relatedItems = related.data ? { ...related.data, items: related.data.items.filter((r) => r.id !== p.id) } : undefined;

  return (
    <div className="pb-24 md:pb-0">
      <div className="mx-auto max-w-6xl px-4 py-10 sm:px-6 lg:px-8">
        <div className="grid gap-10 md:grid-cols-2">
          <PdpGallery images={galleryImages} alt={p.name} />

          <div className="flex flex-col gap-5">
            <div>
              <span className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
                {categoryLabel(p.category)}
              </span>
              <h1 className="font-display mt-1 text-3xl font-semibold text-brown-deep sm:text-4xl">{p.name}</h1>
              <p className="mt-1 text-sm text-muted-foreground">SKU {p.sku}</p>
            </div>

            <p className="font-display text-2xl font-semibold text-brown-deep">
              {p.currency} {p.price}
            </p>

            {p.description && <p className="text-sm leading-relaxed text-muted-foreground">{p.description}</p>}

            {materialTags.length > 0 && (
              <div className="flex flex-wrap gap-2">
                {materialTags.map((tag) => (
                  <Badge key={tag} variant="secondary" className="capitalize">
                    {tag.replace(/_/g, " ")}
                  </Badge>
                ))}
              </div>
            )}

            <Separator />

            <div className="hidden md:block">
              <PdpCtaBlock product={p} />
            </div>

            <div className="flex flex-col gap-3 rounded-lg bg-champagne/30 p-4 text-sm text-muted-foreground">
              <div className="flex items-center gap-2">
                <Truck className="size-4 shrink-0 text-gold-deep" /> Complimentary insured shipping
              </div>
              <div className="flex items-center gap-2">
                <ShieldCheck className="size-4 shrink-0 text-gold-deep" /> Certified purity &amp; craftsmanship
              </div>
              <div className="flex items-center gap-2">
                <RefreshCw className="size-4 shrink-0 text-gold-deep" /> Lifetime exchange promise
              </div>
            </div>
          </div>
        </div>
      </div>

      {relatedItems && relatedItems.items.length > 0 && (
        <ProductRail
          title="You may also like"
          subtitle={`More from ${categoryLabel(p.category)}`}
          query={{ data: relatedItems, isLoading: related.isLoading, isError: related.isError }}
        />
      )}

      {/* Sticky mobile CTA */}
      <div className="fixed inset-x-0 bottom-0 z-30 border-t border-border bg-background/95 p-3 backdrop-blur-sm md:hidden">
        <PdpCtaBlock product={p} compact />
      </div>
    </div>
  );
}
