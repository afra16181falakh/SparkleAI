"use client";

import { useEffect, useRef, useState } from "react";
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
  const [mode, setMode] = useState<"camera" | "upload" | null>(null);
  const [elapsed, setElapsed] = useState(0);
  const [uploadedPhoto, setUploadedPhoto] = useState<string | null>(null);
  const [cameraError, setCameraError] = useState<string | null>(null);
  const [hasCameraStream, setHasCameraStream] = useState(false);
  const videoRef = useRef<HTMLVideoElement>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const assets = useStorefrontProductAssets(target?.productId);
  const startSession = useStartTryonSession();
  const endSession = useEndTryonSession();

  function stopCamera() {
    streamRef.current?.getTracks().forEach((t) => t.stop());
    streamRef.current = null;
    setHasCameraStream(false);
  }

  function resetAndClose() {
    stopCamera();
    if (uploadedPhoto) URL.revokeObjectURL(uploadedPhoto);
    close();
    setStage("choose");
    setMode(null);
    setElapsed(0);
    setUploadedPhoto(null);
    setCameraError(null);
  }

  useEffect(() => {
    if (stage !== "live") return;
    const id = setInterval(() => setElapsed((s) => s + 1), 1000);
    return () => clearInterval(id);
  }, [stage]);

  useEffect(() => stopCamera, []);

  // Attach the live camera stream once the <video> element is actually
  // mounted (only true once stage === "live").
  useEffect(() => {
    if (stage === "live" && mode === "camera" && hasCameraStream && videoRef.current && streamRef.current) {
      videoRef.current.srcObject = streamRef.current;
    }
  }, [stage, mode, hasCameraStream]);

  if (!target) return null;

  const thumbnail = assets.data?.items[0]?.thumbnail_url ?? assets.data?.items[0]?.glb_url ?? null;
  const hasActiveAsset = !assets.isLoading && (assets.data?.items.length ?? 0) > 0;

  async function beginSession(selectedMode: "camera" | "upload") {
    if (!target) return;

    if (selectedMode === "upload") {
      fileInputRef.current?.click();
      return;
    }

    trackEvent("product_viewed", { productId: target.productId, payload: { entry: "tryon_modal" } });
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "user" } });
      streamRef.current = stream;
      setHasCameraStream(true);
    } catch {
      setCameraError("Camera access was denied or unavailable. You can still preview the flow below.");
    }
    await startSession.mutateAsync({ productId: target.productId, deviceType: selectedMode });
    if (thumbnail) trackEvent("asset_loaded", { productId: target.productId });
    setMode("camera");
    setStage("live");
  }

  async function onPhotoSelected(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file || !target) return;
    setUploadedPhoto(URL.createObjectURL(file));
    trackEvent("product_viewed", { productId: target.productId, payload: { entry: "tryon_modal" } });
    await startSession.mutateAsync({ productId: target.productId, deviceType: "upload" });
    if (thumbnail) trackEvent("asset_loaded", { productId: target.productId });
    setMode("upload");
    setStage("live");
  }

  async function finishSession() {
    stopCamera();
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

        <input
          ref={fileInputRef}
          type="file"
          accept="image/*"
          className="hidden"
          onChange={onPhotoSelected}
        />

        {stage === "choose" && (
          <div className="flex flex-col gap-4 pt-2">
            {!assets.isLoading && !hasActiveAsset && (
              <p className="rounded-md bg-muted px-3 py-2 text-sm text-muted-foreground">
                This piece doesn&apos;t have a try-on model uploaded yet — the experience below still starts a real
                session so you can preview the flow.
              </p>
            )}
            {cameraError && (
              <p className="rounded-md bg-destructive/10 px-3 py-2 text-sm text-destructive">{cameraError}</p>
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
              {mode === "camera" && hasCameraStream ? (
                <video ref={videoRef} autoPlay muted playsInline className="size-full object-cover" />
              ) : mode === "upload" && uploadedPhoto ? (
                // eslint-disable-next-line @next/next/no-img-element -- local blob URL, next/image can't optimize it
                <img src={uploadedPhoto} alt="Your photo" className="size-full object-cover" />
              ) : thumbnail ? (
                <Image src={thumbnail} alt={target.name} fill className="object-contain p-8" unoptimized />
              ) : (
                <Sparkles className="size-10 text-gold-deep/60" />
              )}

              {/* Reference chip of the actual piece — real jewelry-fitting
                  overlay isn't implemented yet, this is an honest stand-in. */}
              {thumbnail && (mode === "camera" || mode === "upload") && (
                <div className="absolute bottom-3 right-3 flex size-14 items-center justify-center overflow-hidden rounded-lg border-2 border-background bg-background/90 shadow-md">
                  <Image src={thumbnail} alt={target.name} fill className="object-contain p-1" unoptimized />
                </div>
              )}

              <span className="absolute left-3 top-3 flex items-center gap-1.5 rounded-full bg-black/60 px-2.5 py-1 text-xs font-medium text-white">
                <span className="size-1.5 animate-pulse rounded-full bg-red-500" /> LIVE ·{" "}
                {String(Math.floor(elapsed / 60)).padStart(2, "0")}:{String(elapsed % 60).padStart(2, "0")}
              </span>
            </div>
            <p className="text-center text-xs text-muted-foreground">
              {mode === "camera" && !hasCameraStream
                ? "Camera preview unavailable — session is still tracked."
                : "Live session tracked. Automatic jewelry-fit overlay isn't implemented yet — the piece is shown as a reference only."}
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
