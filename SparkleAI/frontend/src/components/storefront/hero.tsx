import Link from "next/link";
import { Sparkles } from "lucide-react";
import { Button } from "@/components/ui/button";

export function Hero() {
  return (
    <section className="relative overflow-hidden bg-gradient-to-b from-champagne/60 via-ivory to-background">
      <div className="mx-auto flex max-w-7xl flex-col items-center gap-6 px-4 py-20 text-center sm:px-6 sm:py-28 lg:px-8">
        <span className="inline-flex items-center gap-1.5 rounded-full border border-gold/40 bg-background/70 px-3 py-1 text-xs font-medium tracking-wide text-gold-deep">
          <Sparkles className="size-3.5" /> AI Virtual Try-On, now live
        </span>
        <h1 className="font-display max-w-2xl text-4xl font-semibold leading-tight text-brown-deep sm:text-5xl md:text-6xl">
          Jewelry you can see on yourself, before it ever arrives
        </h1>
        <p className="max-w-xl text-base text-muted-foreground sm:text-lg">
          Discover necklaces, earrings, rings, bangles and bracelets crafted for every occasion — then try each
          piece on instantly with SparkleAI&apos;s virtual try-on.
        </p>
        <div className="flex flex-col gap-3 sm:flex-row">
          <Button size="lg" className="px-8" render={<Link href="/collections">Shop the collection</Link>} />
          <Button size="lg" variant="outline" className="px-8" render={<Link href="/collections/necklace">Explore new arrivals</Link>} />
        </div>
      </div>
    </section>
  );
}
