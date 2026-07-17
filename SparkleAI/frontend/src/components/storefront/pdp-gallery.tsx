"use client";

import { useState } from "react";
import Image from "next/image";
import { Sparkles } from "lucide-react";
import { cn } from "@/lib/utils";

export function PdpGallery({ images, alt }: { images: string[]; alt: string }) {
  const [active, setActive] = useState(0);
  const shown = images.length > 0 ? images : [];

  return (
    <div className="flex flex-col gap-3">
      <div className="relative aspect-square w-full overflow-hidden rounded-xl bg-champagne/50">
        {shown[active] ? (
          <Image src={shown[active]} alt={alt} fill unoptimized className="object-cover" priority />
        ) : (
          <div className="flex size-full items-center justify-center text-brown-deep/30">
            <Sparkles className="size-16" />
          </div>
        )}
      </div>
      {shown.length > 1 && (
        <div className="flex gap-2">
          {shown.map((src, i) => (
            <button
              key={src + i}
              onClick={() => setActive(i)}
              className={cn(
                "relative size-16 shrink-0 overflow-hidden rounded-lg border-2 transition-all duration-200 hover:-translate-y-0.5 hover:opacity-90",
                active === i ? "border-gold" : "border-transparent",
              )}
            >
              <Image src={src} alt="" fill unoptimized className="object-cover" />
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
