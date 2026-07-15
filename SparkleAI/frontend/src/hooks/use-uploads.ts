import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useState, useCallback } from "react";
import { apiClient } from "@/lib/api/client";
import { unwrap } from "@/lib/api/unwrap";
import { parseApiError, type AppError } from "@/lib/api/errors";

type FileKind = "glb" | "thumbnail";

async function uploadToPresignedPost(url: string, fields: Record<string, string>, file: File) {
  const formData = new FormData();
  for (const [key, value] of Object.entries(fields)) {
    formData.append(key, value);
  }
  // S3-compatible presigned POST requires the file field last.
  formData.append("file", file);

  const res = await fetch(url, { method: "POST", body: formData });
  if (!res.ok) {
    throw parseApiError(res.status, undefined);
  }
}

export type UploadStage = "idle" | "presigning" | "uploading" | "confirming" | "done" | "error";

/**
 * Orchestrates the full 3-step flow the backend requires: presign -> upload
 * the file straight to storage -> confirm. See backend README's "Object
 * storage" section for why POST (not PUT) is the primary path.
 */
export function useAssetUpload(assetId: string) {
  const queryClient = useQueryClient();
  const [stage, setStage] = useState<UploadStage>("idle");
  const [error, setError] = useState<AppError | null>(null);

  const upload = useCallback(
    async (file: File, fileKind: FileKind) => {
      setError(null);
      try {
        setStage("presigning");
        const presign = unwrap(
          await apiClient.POST("/api/v1/uploads/presign", {
            body: { asset_id: assetId, file_kind: fileKind, content_type: file.type || "application/octet-stream" },
          }),
        );

        setStage("uploading");
        await uploadToPresignedPost(presign.url, presign.fields, file);

        setStage("confirming");
        unwrap(
          await apiClient.POST("/api/v1/uploads/confirm", {
            body: { asset_id: assetId, file_kind: fileKind, storage_key: presign.storage_key },
          }),
        );

        setStage("done");
        queryClient.invalidateQueries({ queryKey: ["assets"] });
      } catch (err) {
        setStage("error");
        setError(err as AppError);
        throw err;
      }
    },
    [assetId, queryClient],
  );

  return { upload, stage, error, reset: () => setStage("idle") };
}

/** Presign a PUT URL directly — used by programmatic/API-key clients per the
 * backend's design; kept here for completeness even though the primary UI
 * flow above uses the POST path. */
export function usePresignPut() {
  return useMutation({
    mutationFn: async (params: { assetId: string; fileKind: FileKind; contentType: string }) =>
      unwrap(
        await apiClient.POST("/api/v1/uploads/presign-put", {
          body: { asset_id: params.assetId, file_kind: params.fileKind, content_type: params.contentType },
        }),
      ),
  });
}
