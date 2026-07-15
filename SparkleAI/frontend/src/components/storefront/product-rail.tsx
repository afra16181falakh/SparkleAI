import Link from "next/link";
import { ProductCard } from "@/components/storefront/product-card";
import { Skeleton } from "@/components/ui/skeleton";
import type { components } from "@/lib/api/schema";

type Product = components["schemas"]["ProductOut"];

interface ProductRailProps {
  title: string;
  subtitle?: string;
  viewAllHref?: string;
  /** Deliberately loose (not the full UseQueryResult type) so callers can
   * pass a derived/filtered view — e.g. the PDP's "related products" rail
   * filters the current product out of a query's results before handing it
   * off here. */
  query: {
    data?: { items: Product[] };
    isLoading: boolean;
    isError: boolean;
  };
}

export function ProductRail({ title, subtitle, viewAllHref, query }: ProductRailProps) {
  return (
    <section className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
      <div className="mb-8 flex items-end justify-between gap-4">
        <div>
          <h2 className="font-display text-3xl font-semibold text-brown-deep">{title}</h2>
          {subtitle && <p className="mt-1 text-sm text-muted-foreground">{subtitle}</p>}
        </div>
        {viewAllHref && (
          <Link href={viewAllHref} className="hidden shrink-0 text-sm font-medium text-gold-deep hover:underline sm:block">
            View all →
          </Link>
        )}
      </div>

      {query.isError && (
        <p className="rounded-md bg-destructive/10 px-4 py-3 text-sm text-destructive">
          Couldn&apos;t load products right now. Please try again shortly.
        </p>
      )}

      {query.isLoading && (
        <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4">
          {Array.from({ length: 4 }).map((_, i) => (
            <div key={i} className="flex flex-col gap-3">
              <Skeleton className="aspect-[4/5] w-full rounded-lg" />
              <Skeleton className="h-4 w-2/3" />
              <Skeleton className="h-4 w-1/3" />
            </div>
          ))}
        </div>
      )}

      {query.data && query.data.items.length === 0 && (
        <p className="py-8 text-center text-sm text-muted-foreground">No pieces here yet — check back soon.</p>
      )}

      {query.data && query.data.items.length > 0 && (
        <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4">
          {query.data.items.map((product) => (
            <ProductCard key={product.id} product={product} />
          ))}
        </div>
      )}
    </section>
  );
}
