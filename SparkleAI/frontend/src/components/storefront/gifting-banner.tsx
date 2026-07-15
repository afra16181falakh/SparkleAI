import Link from "next/link";

/**
 * There's no "occasion"/"gifting collection" concept on the backend — these
 * are static editorial groupings that link to real category filters, not a
 * fetched merchandising taxonomy. Labeling this here rather than pretending
 * it's backend-driven.
 */
const EDITS = [
  { title: "The Wedding Edit", copy: "Statement necklaces and bangles for the big day.", href: "/collections/necklace" },
  { title: "Everyday Elegance", copy: "Earrings and rings light enough to wear daily.", href: "/collections/earring" },
  { title: "Gifts They'll Treasure", copy: "Bracelets and bangles for every celebration.", href: "/collections/bracelet" },
];

export function GiftingBanner() {
  return (
    <section className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
      <div className="mb-8 flex flex-col items-center gap-2 text-center">
        <h2 className="font-display text-3xl font-semibold text-brown-deep">Gifting, made personal</h2>
        <p className="text-sm text-muted-foreground">Curated edits for every occasion</p>
      </div>
      <div className="grid gap-4 sm:grid-cols-3">
        {EDITS.map((edit) => (
          <Link
            key={edit.title}
            href={edit.href}
            className="group flex flex-col justify-end gap-1 rounded-xl border border-border/70 bg-gradient-to-br from-champagne/60 to-ivory p-6 transition-all hover:-translate-y-0.5 hover:shadow-md"
            style={{ minHeight: "12rem" }}
          >
            <h3 className="font-display text-xl font-semibold text-brown-deep">{edit.title}</h3>
            <p className="text-sm text-muted-foreground">{edit.copy}</p>
            <span className="mt-2 text-sm font-medium text-gold-deep group-hover:underline">Shop now →</span>
          </Link>
        ))}
      </div>
    </section>
  );
}
