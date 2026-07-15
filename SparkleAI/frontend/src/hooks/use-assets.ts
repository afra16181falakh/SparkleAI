import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "@/lib/api/client";
import { unwrap } from "@/lib/api/unwrap";
import type { components } from "@/lib/api/schema";

type JewelleryAssetCreate = components["schemas"]["JewelleryAssetCreate"];
type JewelleryAssetUpdate = components["schemas"]["JewelleryAssetUpdate"];
type AssetStatus = components["schemas"]["AssetStatus"];

export function useAssets(filters: { page?: number; page_size?: number; status?: AssetStatus } = {}) {
  return useQuery({
    queryKey: ["assets", filters],
    queryFn: async () => unwrap(await apiClient.GET("/api/v1/assets", { params: { query: filters } })),
  });
}

export function useAssetsForProduct(productId: string | undefined) {
  const assetsQuery = useAssets({ page_size: 100 });
  return {
    ...assetsQuery,
    data: assetsQuery.data
      ? { ...assetsQuery.data, items: assetsQuery.data.items.filter((a) => a.product_id === productId) }
      : undefined,
  };
}

export function useCreateAsset() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (payload: JewelleryAssetCreate) =>
      unwrap(await apiClient.POST("/api/v1/assets", { body: payload })),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["assets"] });
    },
  });
}

export function useUpdateAsset(assetId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (payload: JewelleryAssetUpdate) =>
      unwrap(
        await apiClient.PATCH("/api/v1/assets/{asset_id}", {
          params: { path: { asset_id: assetId } },
          body: payload,
        }),
      ),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["assets"] });
    },
  });
}
