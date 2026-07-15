import { MapPin } from "lucide-react";
import { Button } from "@/components/ui/button";

/**
 * Static informational block — there's no store-locator or inventory-by-
 * location backend, so this deliberately doesn't pretend to look up real
 * store data. It's copy + a disabled CTA rather than a fake working search.
 */
export function FindInStore() {
  return (
    <section className="mx-auto max-w-7xl px-4 pb-16 sm:px-6 lg:px-8">
      <div className="flex flex-col items-center gap-4 rounded-2xl border border-border/70 bg-card px-6 py-10 text-center">
        <MapPin className="size-8 text-gold-deep" />
        <h3 className="font-display text-2xl font-semibold text-brown-deep">Prefer to see it in person?</h3>
        <p className="max-w-md text-sm text-muted-foreground">
          Book a private appointment at one of our boutiques and try on pieces with a personal stylist.
        </p>
        <Button variant="outline" disabled>
          Find a store near you
        </Button>
      </div>
    </section>
  );
}
