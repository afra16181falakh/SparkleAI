import { ShieldCheck, Gem, Leaf, RefreshCw, FileCheck, Wrench } from "lucide-react";

const POINTS = [
  { icon: Gem, title: "Certified purity", body: "Every gemstone and metal is hallmark-certified." },
  { icon: ShieldCheck, title: "Master craftsmanship", body: "Hand-finished by artisans with decades of expertise." },
  { icon: Leaf, title: "Ethically sourced", body: "Responsibly sourced materials, traceable end to end." },
  { icon: RefreshCw, title: "Lifetime exchange", body: "Exchange your piece anytime against its current value." },
  { icon: FileCheck, title: "Transparent pricing", body: "Clear breakdown of metal, stone, and making charges." },
  { icon: Wrench, title: "Free maintenance", body: "Complimentary cleaning and polishing, always." },
];

export function TrustStrip() {
  return (
    <section className="border-y border-border/70 bg-champagne/30">
      <div className="mx-auto grid max-w-7xl grid-cols-2 gap-8 px-4 py-10 sm:px-6 md:grid-cols-3 lg:grid-cols-6 lg:px-8">
        {POINTS.map((p) => (
          <div
            key={p.title}
            className="flex flex-col items-center gap-2 rounded-lg p-2 text-center transition-transform duration-200 hover:-translate-y-0.5"
          >
            <p.icon className="size-6 text-gold-deep" />
            <p className="text-sm font-medium text-brown-deep">{p.title}</p>
            <p className="text-xs text-muted-foreground">{p.body}</p>
          </div>
        ))}
      </div>
    </section>
  );
}
