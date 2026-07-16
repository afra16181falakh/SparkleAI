"use client";

import { useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { X } from "lucide-react";
import { ProductCard } from "@/components/storefront/product-card";
import { Skeleton } from "@/components/ui/skeleton";
import { Button } from "@/components/ui/button";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { useStorefrontProducts, type ProductFilters } from "@/hooks/use-storefront";
import { categoryLabel, type CategoryValue } from "@/lib/storefront/config";

const SORT_OPTIONS = [
  { value: "created_at:desc", label: "Newest" },
  { value: "price:asc", label: "Price: Low to High" },
  { value: "price:desc", label: "Price: High to Low" },
  { value: "name:asc", label: "Name: A to Z" },
] as const;

export function CollectionView({ category }: { category?: CategoryValue }) {
  const searchParams = useSearchParams();
  const [sort, setSort] = useState<string>("created_at:desc");
  const search = searchParams.get("q") ?? undefined;

  const [sortBy, sortDir] = sort.split(":") as [ProductFilters["sortBy"], ProductFilters["sortDir"]];
  const products = useStorefrontProducts({ category, search, sortBy, sortDir, pageSize: 24 });

  const title = category ? categoryLabel(category) : "All Collections";

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
      <div className="mb-8 flex flex-col gap-2">
        <h1 className="font-display text-3xl font-semibold text-brown-deep sm:text-4xl">{title}</h1>
        {search && <p className="text-sm text-muted-foreground">Results for &ldquo;{search}&rdquo;</p>}
      </div>

      <div className="mb-6 flex items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <p className="text-sm text-muted-foreground">{products.data ? `${products.data.total} pieces` : ""}</p>
          {category && (
            <Link
              href="/collections"
              className="flex items-center gap-1 rounded-full bg-secondary px-2.5 py-1 text-xs font-medium text-gold-deep transition-colors hover:bg-secondary/70"
            >
              {categoryLabel(category)} <X className="size-3" />
            </Link>
          )}
        </div>
        <Select value={sort} onValueChange={(value) => value && setSort(value)}>
          <SelectTrigger className="w-48">
            <SelectValue>{(value: string) => SORT_OPTIONS.find((o) => o.value === value)?.label ?? "Sort"}</SelectValue>
          </SelectTrigger>
          <SelectContent>
            {SORT_OPTIONS.map((o) => (
              <SelectItem key={o.value} value={o.value}>
                {o.label}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      {products.isError && (
        <p className="rounded-md bg-destructive/10 px-4 py-3 text-sm text-destructive">
          Couldn&apos;t load this collection right now. Please try again shortly.
        </p>
      )}

      {products.isLoading && (
        <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-4">
          {Array.from({ length: 8 }).map((_, i) => (
            <div key={i} className="flex flex-col gap-3">
              <Skeleton className="aspect-[4/5] w-full rounded-lg" />
              <Skeleton className="h-4 w-2/3" />
              <Skeleton className="h-4 w-1/3" />
            </div>
          ))}
        </div>
      )}

      {products.data && products.data.items.length === 0 && (
        <div className="flex flex-col items-center gap-3 py-20 text-center">
          <p className="font-medium text-brown-deep">No pieces found</p>
          <p className="text-sm text-muted-foreground">Try a different category or search term.</p>
          <Button variant="outline" size="sm" className="mt-1" render={<Link href="/collections">Browse all collections</Link>} />
        </div>
      )}

      {products.data && products.data.items.length > 0 && (
        <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-4">
          {products.data.items.map((product) => (
            <ProductCard key={product.id} product={product} />
          ))}
        </div>
      )}
    </div>
  );
}
