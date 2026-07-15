"use client";

import { use, Suspense } from "react";
import { notFound } from "next/navigation";
import { CollectionView } from "@/components/storefront/collection-view";
import { CATEGORIES, type CategoryValue } from "@/lib/storefront/config";

export default function CategoryCollectionPage({ params }: { params: Promise<{ category: string }> }) {
  const { category } = use(params);
  const isValid = CATEGORIES.some((c) => c.value === category);
  if (!isValid) notFound();

  return (
    <Suspense fallback={null}>
      <CollectionView category={category as CategoryValue} />
    </Suspense>
  );
}
