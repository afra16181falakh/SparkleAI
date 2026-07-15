import Link from "next/link";
import { Gem, CircleDot, Sparkle, CircleDashed, Watch } from "lucide-react";
import { CATEGORIES } from "@/lib/storefront/config";

const ICONS: Record<string, typeof Gem> = {
  necklace: Gem,
  earring: Sparkle,
  ring: CircleDot,
  bangle: CircleDashed,
  bracelet: Watch,
};

export function CategoryGrid() {
  return (
    <section className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
      <div className="mb-8 flex flex-col items-center gap-2 text-center">
        <h2 className="font-display text-3xl font-semibold text-brown-deep">Shop by category</h2>
        <p className="text-sm text-muted-foreground">Every piece is ready for AI virtual try-on</p>
      </div>
      <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-5">
        {CATEGORIES.map((c) => {
          const Icon = ICONS[c.value];
          return (
            <Link
              key={c.value}
              href={`/collections/${c.value}`}
              className="group flex flex-col items-center gap-3 rounded-xl border border-border/70 bg-card px-4 py-8 text-center transition-all hover:-translate-y-0.5 hover:border-gold hover:shadow-md"
            >
              <span className="flex size-14 items-center justify-center rounded-full bg-champagne/70 text-gold-deep transition-colors group-hover:bg-gold/20">
                <Icon className="size-6" />
              </span>
              <span className="font-medium text-brown-deep">{c.label}</span>
            </Link>
          );
        })}
      </div>
    </section>
  );
}
