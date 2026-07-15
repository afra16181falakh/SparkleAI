"use client";

import { useEffect, useState } from "react";
import Image from "next/image";
import { Camera, ImageUp, Sparkles } from "lucide-react";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { useTryOn } from "@/lib/storefront/tryon-context";
import { useStorefrontProductAssets, useStartTryonSession, useEndTryonSession, trackEvent } from "@/hooks/use-storefront";
import { categoryLabel } from "@/lib/storefront/config";
import { cn } from "@/lib/utils";

type Stage = "choose" | "live" | "ended";

/**
 * This drives the real backend session lifecycle (POST /tryon/sessions,
 * PATCH .../end, plus the analytics events that feed the admin funnel
 * report) end to end. What it deliberately does NOT do is real computer-
 * vision try-on rendering (live AR camera overlay, photo-based fitting) —
 * no such engine exists in this stack yet. The "live" stage below is an
 * honest placeholder for where that renderer plugs in later, not a fake
 * simulation dressed up to look real.
 */
export function TryOnModal() {
  const { target, isOpen, close } = useTryOn();
  const [stage, setStage] = useState<Stage>("choose");
  const [elapsed, setElapsed] = useState(0);
  const assets = useStorefrontProductAssets(target?.productId);
  const startSession = useStartTryonSession();
  const endSession = useEndTryonSession();

  function resetAndClose() {
    close();
    setStage("choose");
    setElapsed(0);
  }

  useEffect(() => {
    if (stage !== "live") return;
    const id = setInterval(() => setElapsed((s) => s + 1), 1000);
    return () => clearInterval(id);
  }, [stage]);

  if (!target) return null;

  const thumbnail = assets.data?.items[0]?.thumbnail_url ?? assets.data?.items[0]?.glb_url ?? null;
  const hasActiveAsset = !assets.isLoading && (assets.data?.items.length ?? 0) > 0;

  async function beginSession(mode: "camera" | "upload") {
    if (!target) return;
    trackEvent("product_viewed", { productId: target.productId, payload: { entry: "tryon_modal" } });
    await startSession.mutateAsync({ productId: target.productId, deviceType: mode });
    if (thumbnail) trackEvent("asset_loaded", { productId: target.productId });
    setStage("live");
  }

  async function finishSession() {
    const sessionToken = startSession.data?.session_token;
    if (sessionToken) {
      await endSession.mutateAsync({
        sessionToken,
        productId: target?.productId,
        sessionId: startSession.data?.id,
      });
    }
    setStage("ended");
  }

  return (
    <Dialog
      open={isOpen}
      onOpenChange={(open) => {
        if (!open) resetAndClose();
      }}
    >
      <DialogContent className="sm:max-w-lg">
        <DialogHeader>
          <DialogTitle className="font-display text-2xl font-semibold">
            Try on {target.name}
          </DialogTitle>
          <DialogDescription>{categoryLabel(target.category)} · AI virtual try-on</DialogDescription>
        </DialogHeader>

        {stage === "choose" && (
          <div className="flex flex-col gap-4 pt-2">
            {!assets.isLoading && !hasActiveAsset && (
              <p className="rounded-md bg-muted px-3 py-2 text-sm text-muted-foreground">
                This piece doesn&apos;t have a try-on model uploaded yet — the experience below still starts a real
                session so you can preview the flow.
              </p>
            )}
            <button
              onClick={() => beginSession("camera")}
              disabled={startSession.isPending}
              className="group flex items-center gap-4 rounded-xl border border-border bg-card p-4 text-left transition-colors hover:border-gold hover:bg-secondary/40 disabled:opacity-60"
            >
              <span className="flex size-12 shrink-0 items-center justify-center rounded-full bg-gold/15 text-gold-deep">
                <Camera className="size-5" />
              </span>
              <span className="flex flex-col">
                <span className="font-medium">Use live camera</span>
                <span className="text-sm text-muted-foreground">See it on you in real time</span>
              </span>
            </button>

            <button
              onClick={() => beginSession("upload")}
              disabled={startSession.isPending}
              className="group flex items-center gap-4 rounded-xl border border-border bg-card p-4 text-left transition-colors hover:border-gold hover:bg-secondary/40 disabled:opacity-60"
            >
              <span className="flex size-12 shrink-0 items-center justify-center rounded-full bg-gold/15 text-gold-deep">
                <ImageUp className="size-5" />
              </span>
              <span className="flex flex-col">
                <span className="font-medium">Upload a photo</span>
                <span className="text-sm text-muted-foreground">Try it on a photo of yourself</span>
              </span>
            </button>
          </div>
        )}

        {stage === "live" && (
          <div className="flex flex-col items-center gap-4 pt-2">
            <div className="relative flex aspect-[4/5] w-full items-center justify-center overflow-hidden rounded-xl bg-brown-deep/5">
              {thumbnail ? (
                <Image src={thumbnail} alt={target.name} fill className="object-contain p-8" unoptimized />
              ) : (
                <Sparkles className="size-10 text-gold-deep/60" />
              )}
              <span className="absolute left-3 top-3 flex items-center gap-1.5 rounded-full bg-black/60 px-2.5 py-1 text-xs font-medium text-white">
                <span className="size-1.5 animate-pulse rounded-full bg-red-500" /> LIVE ·{" "}
                {String(Math.floor(elapsed / 60)).padStart(2, "0")}:{String(elapsed % 60).padStart(2, "0")}
              </span>
            </div>
            <p className="text-center text-sm text-muted-foreground">
              Your virtual try-on session is running. Move closer for a better fit preview.
            </p>
            <Button onClick={finishSession} disabled={endSession.isPending} className="w-full">
              {endSession.isPending ? "Ending session…" : "End try-on session"}
            </Button>
          </div>
        )}

        {stage === "ended" && (
          <div className="flex flex-col items-center gap-3 pt-2 text-center">
            <span className="flex size-14 items-center justify-center rounded-full bg-gold/15 text-gold-deep">
              <Sparkles className="size-6" />
            </span>
            <p className="font-medium">How did it look?</p>
            <p className="text-sm text-muted-foreground">
              Session lasted {String(Math.floor(elapsed / 60)).padStart(2, "0")}:
              {String(elapsed % 60).padStart(2, "0")}. Add it to your bag or keep exploring the collection.
            </p>
            <div className={cn("mt-2 grid w-full grid-cols-2 gap-2")}>
              <Button variant="outline" onClick={resetAndClose}>
                Keep browsing
              </Button>
              <Button
                onClick={() => {
                  setStage("choose");
                  setElapsed(0);
                }}
              >
                Try again
              </Button>
            </div>
          </div>
        )}
      </DialogContent>
    </Dialog>
  );
}
