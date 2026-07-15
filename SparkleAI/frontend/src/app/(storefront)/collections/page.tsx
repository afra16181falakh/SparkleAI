import { Suspense } from "react";
import { CollectionView } from "@/components/storefront/collection-view";

export default function AllCollectionsPage() {
  return (
    <Suspense fallback={null}>
      <CollectionView />
    </Suspense>
  );
}
