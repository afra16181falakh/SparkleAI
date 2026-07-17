import Link from "next/link";
import { Camera, ImageUp, ShieldCheck } from "lucide-react";
import { Button } from "@/components/ui/button";

export function TryOnCtaBlock() {
  return (
    <section className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
      <div className="grid items-center gap-10 rounded-2xl bg-brown-deep px-6 py-12 text-ivory sm:px-12 md:grid-cols-2">
        <div className="flex flex-col gap-4">
          <span className="w-fit rounded-full bg-ivory/10 px-3 py-1 text-xs font-medium tracking-wide text-gold">
            AI VIRTUAL TRY-ON
          </span>
          <h2 className="font-display text-3xl font-semibold sm:text-4xl">See it on you, instantly</h2>
          <p className="text-ivory/80">
            No more guessing how a piece will look. Use your camera or upload a photo, and SparkleAI shows you the
            fit on any necklace, earring, ring, bangle or bracelet in the collection.
          </p>
          <div className="flex flex-col gap-3 sm:flex-row">
            <Button size="lg" className="bg-gold text-brown-deep hover:bg-gold/90" render={<Link href="/collections">Find a piece to try</Link>} />
          </div>
        </div>
        <div className="flex flex-col gap-4">
          <div className="flex items-center gap-3 rounded-lg bg-ivory/5 p-4 transition-all duration-200 hover:-translate-y-0.5 hover:bg-ivory/10">
            <Camera className="size-5 shrink-0 text-gold" />
            <p className="text-sm text-ivory/90">Live camera preview — see the piece move with you</p>
          </div>
          <div className="flex items-center gap-3 rounded-lg bg-ivory/5 p-4 transition-all duration-200 hover:-translate-y-0.5 hover:bg-ivory/10">
            <ImageUp className="size-5 shrink-0 text-gold" />
            <p className="text-sm text-ivory/90">Upload a photo and preview it at your own pace</p>
          </div>
          <div className="flex items-center gap-3 rounded-lg bg-ivory/5 p-4 transition-all duration-200 hover:-translate-y-0.5 hover:bg-ivory/10">
            <ShieldCheck className="size-5 shrink-0 text-gold" />
            <p className="text-sm text-ivory/90">Your photos stay private to your session</p>
          </div>
        </div>
      </div>
    </section>
  );
}
