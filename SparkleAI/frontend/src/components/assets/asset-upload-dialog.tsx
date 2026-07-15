"use client";

import { useRef, useState } from "react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Label } from "@/components/ui/label";
import { useAssetUpload } from "@/hooks/use-uploads";
import { UploadCloud, Loader2, CheckCircle2, XCircle } from "lucide-react";

const stageLabels: Record<string, string> = {
  idle: "",
  presigning: "Requesting upload URL…",
  uploading: "Uploading to storage…",
  confirming: "Confirming with backend…",
  done: "Upload complete",
  error: "Upload failed",
};

export function AssetUploadDialog({ assetId, hasGlb }: { assetId: string; hasGlb: boolean }) {
  const [open, setOpen] = useState(false);
  const [glbFile, setGlbFile] = useState<File | null>(null);
  const [thumbFile, setThumbFile] = useState<File | null>(null);
  const glbUpload = useAssetUpload(assetId);
  const thumbUpload = useAssetUpload(assetId);
  const glbInputRef = useRef<HTMLInputElement>(null);
  const thumbInputRef = useRef<HTMLInputElement>(null);

  async function handleUpload() {
    try {
      if (glbFile) await glbUpload.upload(glbFile, "glb");
      if (thumbFile) await thumbUpload.upload(thumbFile, "thumbnail");
      toast.success("Asset upload confirmed");
      setTimeout(() => setOpen(false), 600);
    } catch {
      toast.error("Upload failed — see details in the dialog");
    }
  }

  const busy = glbUpload.stage !== "idle" && glbUpload.stage !== "done" && glbUpload.stage !== "error";

  return (
    <Dialog
      open={open}
      onOpenChange={(next) => {
        setOpen(next);
        if (!next) {
          setGlbFile(null);
          setThumbFile(null);
          glbUpload.reset();
          thumbUpload.reset();
        }
      }}
    >
      <DialogTrigger
        render={
          <Button size="sm" variant={hasGlb ? "outline" : "default"}>
            <UploadCloud className="size-4" />
            {hasGlb ? "Replace GLB" : "Upload GLB"}
          </Button>
        }
      />
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle>Upload asset files</DialogTitle>
        </DialogHeader>
        <div className="flex flex-col gap-4">
          <div className="flex flex-col gap-1.5">
            <Label>GLB model (required)</Label>
            <input
              ref={glbInputRef}
              type="file"
              accept=".glb,model/gltf-binary"
              onChange={(e) => setGlbFile(e.target.files?.[0] ?? null)}
              className="text-sm file:mr-3 file:rounded-md file:border file:bg-secondary file:px-3 file:py-1.5 file:text-sm"
            />
          </div>
          <div className="flex flex-col gap-1.5">
            <Label>Thumbnail (optional)</Label>
            <input
              ref={thumbInputRef}
              type="file"
              accept="image/*"
              onChange={(e) => setThumbFile(e.target.files?.[0] ?? null)}
              className="text-sm file:mr-3 file:rounded-md file:border file:bg-secondary file:px-3 file:py-1.5 file:text-sm"
            />
          </div>

          {glbUpload.stage !== "idle" && (
            <div className="flex items-center gap-2 rounded-md bg-muted px-3 py-2 text-sm">
              {glbUpload.stage === "done" ? (
                <CheckCircle2 className="size-4 text-green-600" />
              ) : glbUpload.stage === "error" ? (
                <XCircle className="size-4 text-destructive" />
              ) : (
                <Loader2 className="size-4 animate-spin" />
              )}
              {stageLabels[glbUpload.stage]}
              {glbUpload.error && <span className="text-destructive">— {glbUpload.error.message}</span>}
            </div>
          )}

          <Button onClick={handleUpload} disabled={!glbFile || busy} className="self-end">
            {busy ? "Uploading…" : "Upload"}
          </Button>
        </div>
      </DialogContent>
    </Dialog>
  );
}
