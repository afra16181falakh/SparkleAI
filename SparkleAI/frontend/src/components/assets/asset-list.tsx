"use client";

import { useAssetsForProduct } from "@/hooks/use-assets";
import { useAuth } from "@/lib/auth/auth-context";
import { Permission } from "@/lib/auth/permissions";
import { AssetCreateDialog } from "@/components/assets/asset-create-dialog";
import { AssetUploadDialog } from "@/components/assets/asset-upload-dialog";
import { EmptyState } from "@/components/common/empty-state";
import { ErrorState } from "@/components/common/error-state";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { Box } from "lucide-react";
import type { components } from "@/lib/api/schema";

type ProductCategory = components["schemas"]["ProductCategory"];

export function AssetList({ productId, productCategory }: { productId: string; productCategory: ProductCategory }) {
  const { can } = useAuth();
  const assets = useAssetsForProduct(productId);
  const canWrite = can(Permission.ASSET_WRITE);

  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold">Try-on assets</h2>
        {canWrite && <AssetCreateDialog productId={productId} defaultCategory={productCategory} />}
      </div>

      {assets.isLoading ? (
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
          <Skeleton className="h-24 w-full" />
          <Skeleton className="h-24 w-full" />
        </div>
      ) : assets.isError ? (
        <ErrorState error={assets.error} onRetry={() => assets.refetch()} />
      ) : assets.data?.items.length === 0 ? (
        <EmptyState
          icon={Box}
          title="No assets yet"
          description="Add a try-on asset and upload its GLB model to make it available in the storefront."
        />
      ) : (
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
          {assets.data?.items.map((asset) => (
            <Card key={asset.id}>
              <CardContent className="flex flex-col gap-2 pt-4">
                <div className="flex items-center justify-between">
                  <Badge variant={asset.status === "active" ? "default" : "secondary"} className="capitalize">
                    {asset.status}
                  </Badge>
                  <span className="text-xs text-muted-foreground">v{asset.version}</span>
                </div>
                <p className="text-sm capitalize text-muted-foreground">{asset.category}</p>
                {asset.material_tags.length > 0 && (
                  <div className="flex flex-wrap gap-1">
                    {asset.material_tags.map((tag) => (
                      <Badge key={tag} variant="outline" className="text-xs">
                        {tag}
                      </Badge>
                    ))}
                  </div>
                )}
                {canWrite && (
                  <div className="mt-2">
                    <AssetUploadDialog assetId={asset.id} hasGlb={!!asset.glb_url} />
                  </div>
                )}
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
