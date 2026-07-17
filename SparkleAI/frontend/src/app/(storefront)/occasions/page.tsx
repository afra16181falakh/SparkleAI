import Link from "next/link";
import { Gem } from "lucide-react";
import { OCCASIONS } from "@/lib/storefront/config";

export default function OccasionsIndexPage() {
  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
      <div className="mb-8 flex flex-col gap-2 text-center">
        <h1 className="font-display text-3xl font-semibold text-brown-deep sm:text-4xl">Shop by Occasion</h1>
        <p className="text-sm text-muted-foreground">Curated edits for every milestone</p>
      </div>
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {OCCASIONS.map((o) => (
          <Link
            key={o.value}
            href={`/occasions/${o.value}`}
            className="group flex flex-col gap-2 rounded-xl border border-border/70 bg-gradient-to-br from-champagne/60 to-ivory p-6 transition-all hover:-translate-y-0.5 hover:border-gold hover:shadow-md"
          >
            <Gem className="size-6 text-gold-deep transition-transform group-hover:scale-110" />
            <h2 className="font-display text-xl font-semibold text-brown-deep">{o.label}</h2>
            <p className="text-sm text-muted-foreground">{o.tagline}</p>
            <span className="mt-1 text-sm font-medium text-gold-deep group-hover:underline">Shop now →</span>
          </Link>
        ))}
      </div>
    </div>
  );
}
