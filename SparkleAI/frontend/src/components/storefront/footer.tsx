import Link from "next/link";
import { Gem, ShieldCheck, RefreshCw } from "lucide-react";
import { CATEGORIES } from "@/lib/storefront/config";

export function Footer() {
  return (
    <footer className="border-t border-border/70 bg-champagne/40">
      <div className="mx-auto grid max-w-7xl grid-cols-2 gap-8 px-4 py-12 sm:px-6 md:grid-cols-4 lg:px-8">
        <div className="col-span-2 flex flex-col gap-3 md:col-span-1">
          <span className="font-display text-xl font-semibold text-brown-deep">SparkleAI</span>
          <p className="text-sm text-muted-foreground">
            Fine jewelry, reimagined with AI virtual try-on — see every piece on you before it arrives.
          </p>
        </div>

        <div className="flex flex-col gap-2 text-sm">
          <p className="mb-1 font-medium text-brown-deep">Shop</p>
          {CATEGORIES.map((c) => (
            <Link key={c.value} href={`/collections/${c.value}`} className="text-muted-foreground hover:text-gold-deep">
              {c.label}
            </Link>
          ))}
        </div>

        <div className="flex flex-col gap-2 text-sm">
          <p className="mb-1 font-medium text-brown-deep">Help</p>
          <span className="text-muted-foreground">Shipping &amp; returns</span>
          <span className="text-muted-foreground">Size guide</span>
          <span className="text-muted-foreground">Care &amp; maintenance</span>
          <span className="text-muted-foreground">Contact us</span>
        </div>

        <div className="flex flex-col gap-2 text-sm">
          <p className="mb-1 font-medium text-brown-deep">Brand</p>
          <span className="text-muted-foreground">Our craftsmanship</span>
          <span className="text-muted-foreground">Ethical sourcing</span>
          <span className="text-muted-foreground">Find a store</span>
        </div>
      </div>
      <div className="border-t border-border/70 py-6">
        <div className="mx-auto flex max-w-7xl flex-col items-center gap-4 px-4 sm:flex-row sm:justify-center sm:gap-8">
          <span className="flex items-center gap-1.5 text-xs text-muted-foreground">
            <Gem className="size-3.5 text-gold-deep" /> Certified purity
          </span>
          <span className="flex items-center gap-1.5 text-xs text-muted-foreground">
            <ShieldCheck className="size-3.5 text-gold-deep" /> Ethically sourced
          </span>
          <span className="flex items-center gap-1.5 text-xs text-muted-foreground">
            <RefreshCw className="size-3.5 text-gold-deep" /> Lifetime exchange
          </span>
        </div>
      </div>
      <div className="border-t border-border/70 py-4 text-center text-xs text-muted-foreground">
        © {new Date().getFullYear()} SparkleAI. All rights reserved.
      </div>
    </footer>
  );
}
