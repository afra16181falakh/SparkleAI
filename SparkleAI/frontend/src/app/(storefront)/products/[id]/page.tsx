"use client";

import { use, useEffect } from "react";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Truck, ShieldCheck, RefreshCw, Sparkles, ChevronRight } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { Separator } from "@/components/ui/separator";
import { PdpGallery } from "@/components/storefront/pdp-gallery";
import { PdpCtaBlock } from "@/components/storefront/pdp-cta-block";
import { ProductRail } from "@/components/storefront/product-rail";
import {
  useStorefrontProduct,
  useStorefrontProductAssets,
  useStorefrontProducts,
  useStorefrontProductsByIds,
  trackEvent,
} from "@/hooks/use-storefront";
import { categoryLabel, formatPrice } from "@/lib/storefront/config";
import { recordRecentlyViewed, useRecentlyViewed } from "@/lib/storefront/recently-viewed";
import { isAppError } from "@/lib/api/errors";

function formatSpecLabel(key: string): string {
  return key.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
}

function formatSpecValue(value: unknown): string | null {
  if (value === null || value === undefined || value === "") return null;
  if (typeof value === "object") return null; // skip nested/AR-internal structures
  return String(value);
}

export default function ProductDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const product = useStorefrontProduct(id);
  const assets = useStorefrontProductAssets(id);
  const related = useStorefrontProducts({ category: product.data?.category, pageSize: 5 });
  const recentIds = useRecentlyViewed(id);
  const recentlyViewed = useStorefrontProductsByIds(recentIds);

  useEffect(() => {
    if (product.data) {
      trackEvent("product_viewed", { productId: product.data.id });
      recordRecentlyViewed(product.data.id);
    }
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
  const firstAsset = assets.data?.items[0];
  const galleryImages = [p.thumbnail_url, ...(assets.data?.items.map((a) => a.thumbnail_url) ?? [])].filter(
    (src): src is string => !!src,
  );
  const materialTags = firstAsset?.material_tags ?? [];
  const specEntries = Object.entries({
    ...(firstAsset?.scale_metadata ?? {}),
    ...(firstAsset?.custom_attributes ?? {}),
  })
    .map(([key, value]) => [formatSpecLabel(key), formatSpecValue(value)] as const)
    .filter((entry): entry is [string, string] => entry[1] !== null);
  const relatedItems = related.data ? { ...related.data, items: related.data.items.filter((r) => r.id !== p.id) } : undefined;

  return (
    <div className="pb-28 md:pb-0">
      <div className="mx-auto max-w-6xl px-4 py-6 sm:px-6 sm:py-10 lg:px-8">
        {/* Breadcrumb */}
        <nav className="mb-6 flex items-center gap-1.5 text-xs text-muted-foreground">
          <Link href="/" className="hover:text-gold-deep">
            Home
          </Link>
          <ChevronRight className="size-3" />
          <Link href={`/collections/${p.category}`} className="hover:text-gold-deep">
            {categoryLabel(p.category)}
          </Link>
          <ChevronRight className="size-3" />
          <span className="max-w-40 truncate text-foreground/70 sm:max-w-none">{p.name}</span>
        </nav>

        <div className="grid gap-10 md:grid-cols-2 md:gap-14">
          <PdpGallery images={galleryImages} alt={p.name} />

          <div className="flex flex-col gap-6">
            <div>
              <span className="text-xs font-medium uppercase tracking-[0.15em] text-gold-deep">
                {categoryLabel(p.category)}
              </span>
              <h1 className="font-display mt-1.5 text-3xl font-semibold leading-tight text-brown-deep sm:text-4xl">
                {p.name}
              </h1>
              <p className="mt-1.5 text-sm text-muted-foreground">SKU {p.sku}</p>
            </div>

            <p className="font-display text-3xl font-semibold text-brown-deep">
              {formatPrice(p.price, p.currency)}
            </p>

            {p.description && <p className="text-sm leading-relaxed text-muted-foreground">{p.description}</p>}

            {materialTags.length > 0 && (
              <div className="flex flex-wrap gap-2">
                {materialTags.map((tag) => (
                  <Badge key={tag} variant="secondary" className="rounded-full border-gold/30 bg-champagne/60 capitalize text-brown-deep">
                    {tag.replace(/_/g, " ")}
                  </Badge>
                ))}
              </div>
            )}

            <Separator />

            <div className="hidden md:flex md:flex-col md:gap-2">
              <PdpCtaBlock product={p} />
              <p className="flex items-center gap-1.5 text-xs text-muted-foreground">
                <Sparkles className="size-3.5 shrink-0 text-gold-deep" />
                Try-on session is tracked live; visual AR preview is coming soon.
              </p>
            </div>

            {specEntries.length > 0 && (
              <div className="flex flex-col gap-1 rounded-lg border border-border/70 p-4">
                <p className="mb-1 text-sm font-medium text-brown-deep">Specifications</p>
                <dl className="grid grid-cols-[auto_1fr] gap-x-4 gap-y-2 text-sm">
                  {specEntries.map(([label, value]) => (
                    <div key={label} className="contents">
                      <dt className="text-muted-foreground">{label}</dt>
                      <dd className="text-right font-medium text-brown-deep sm:text-left">{value}</dd>
                    </div>
                  ))}
                </dl>
              </div>
            )}

            <div className="grid grid-cols-1 gap-3 rounded-lg bg-champagne/30 p-4 text-sm text-muted-foreground sm:grid-cols-3 sm:gap-4 sm:text-center">
              <div className="flex items-center gap-2 sm:flex-col sm:items-center sm:gap-1.5">
                <Truck className="size-4 shrink-0 text-gold-deep sm:size-5" />
                <span>Complimentary insured shipping</span>
              </div>
              <div className="flex items-center gap-2 sm:flex-col sm:items-center sm:gap-1.5">
                <ShieldCheck className="size-4 shrink-0 text-gold-deep sm:size-5" />
                <span>Certified purity &amp; craftsmanship</span>
              </div>
              <div className="flex items-center gap-2 sm:flex-col sm:items-center sm:gap-1.5">
                <RefreshCw className="size-4 shrink-0 text-gold-deep sm:size-5" />
                <span>Lifetime exchange promise</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {relatedItems && relatedItems.items.length > 0 && (
        <ProductRail
          title="Complete the look"
          subtitle={`More from ${categoryLabel(p.category)}`}
          query={{ data: relatedItems, isLoading: related.isLoading, isError: related.isError }}
        />
      )}

      {recentlyViewed.data && recentlyViewed.data.items.length > 0 && (
        <ProductRail
          title="Recently viewed"
          query={{ data: recentlyViewed.data, isLoading: false, isError: false }}
        />
      )}

      {/* Sticky mobile CTA */}
      <div className="fixed inset-x-0 bottom-0 z-30 border-t border-border bg-background/95 p-3 pb-[calc(env(safe-area-inset-bottom)+0.75rem)] shadow-[0_-4px_16px_rgba(0,0,0,0.06)] backdrop-blur-sm md:hidden">
        <PdpCtaBlock product={p} compact />
      </div>
    </div>
  );
}
