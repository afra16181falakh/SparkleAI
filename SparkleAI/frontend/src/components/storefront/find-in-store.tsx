import Link from "next/link";
import { MapPin } from "lucide-react";
import { Button } from "@/components/ui/button";

/**
 * Static informational block — there's no store-locator or inventory-by-
 * location backend, so this links to the /stores info page rather than
 * pretending to look up real store data.
 */
export function FindInStore() {
  return (
    <section className="mx-auto max-w-7xl px-4 pb-10 sm:px-6 lg:px-8">
      <div className="flex flex-col items-center gap-4 rounded-2xl border border-border/70 bg-card px-6 py-10 text-center transition-all duration-200 hover:-translate-y-0.5 hover:shadow-md">
        <MapPin className="size-8 text-gold-deep" />
        <h3 className="font-display text-2xl font-semibold text-brown-deep">Prefer to see it in person?</h3>
        <p className="max-w-md text-sm text-muted-foreground">
          Book a private appointment at one of our boutiques and try on pieces with a personal stylist.
        </p>
        <Button variant="outline" render={<Link href="/stores">Find a store near you</Link>} />
      </div>
    </section>
  );
}
