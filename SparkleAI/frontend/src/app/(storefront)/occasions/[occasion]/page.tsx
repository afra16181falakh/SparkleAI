import { notFound } from "next/navigation";
import { ProductCard } from "@/components/storefront/product-card";
import { OCCASIONS } from "@/lib/storefront/config";
import { productsForOccasion } from "@/lib/storefront/mock-catalog";

export function generateStaticParams() {
  return OCCASIONS.map((o) => ({ occasion: o.value }));
}

export default async function OccasionPage({ params }: { params: Promise<{ occasion: string }> }) {
  const { occasion } = await params;
  const meta = OCCASIONS.find((o) => o.value === occasion);
  if (!meta) notFound();

  const products = productsForOccasion(occasion);

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
      <div className="mb-8 flex flex-col gap-2">
        <h1 className="font-display text-3xl font-semibold text-brown-deep sm:text-4xl">{meta.label} Collection</h1>
        <p className="text-sm text-muted-foreground">{meta.tagline}</p>
      </div>

      {products.length === 0 ? (
        <p className="py-20 text-center text-sm text-muted-foreground">No pieces curated for this occasion yet.</p>
      ) : (
        <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-4">
          {products.map((product) => (
            <ProductCard key={product.id} product={product} />
          ))}
        </div>
      )}
    </div>
  );
}
