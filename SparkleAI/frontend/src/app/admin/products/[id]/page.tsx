"use client";

import { use } from "react";
import { useRouter } from "next/navigation";
import { toast } from "sonner";
import { useProduct, useUpdateProduct } from "@/hooks/use-products";
import { useAuth } from "@/lib/auth/auth-context";
import { Permission } from "@/lib/auth/permissions";
import { ProductForm, productToFormValues, type ProductFormValues } from "@/components/products/product-form";
import { AssetList } from "@/components/assets/asset-list";
import { ErrorState } from "@/components/common/error-state";
import { Skeleton } from "@/components/ui/skeleton";
import { Separator } from "@/components/ui/separator";
import { Button } from "@/components/ui/button";
import { ArrowLeft } from "lucide-react";
import { isAppError } from "@/lib/api/errors";

export default function ProductDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const router = useRouter();
  const { can } = useAuth();
  const product = useProduct(id);
  const updateProduct = useUpdateProduct(id);
  const canWrite = can(Permission.PRODUCT_WRITE);

  async function handleSubmit(values: ProductFormValues) {
    try {
      await updateProduct.mutateAsync({
        name: values.name,
        description: values.description || undefined,
        category: values.category,
        price: values.price,
        status: values.status,
      });
      toast.success("Product updated");
    } catch (error) {
      toast.error(isAppError(error) ? error.message : "Failed to update product");
    }
  }

  return (
    <div className="flex flex-col gap-6">
      <Button variant="ghost" size="sm" className="w-fit" onClick={() => router.push("/admin/products")}>
        <ArrowLeft className="size-4" />
        Back to products
      </Button>

      {product.isLoading ? (
        <Skeleton className="h-64 w-full" />
      ) : product.isError ? (
        <ErrorState error={product.error} onRetry={() => product.refetch()} />
      ) : product.data ? (
        <>
          <div>
            <h1 className="text-2xl font-semibold">{product.data.name}</h1>
            <p className="font-mono text-sm text-muted-foreground">{product.data.sku}</p>
          </div>

          <div className="max-w-2xl">
            <ProductForm
              defaultValues={productToFormValues(product.data)}
              onSubmit={handleSubmit}
              submitLabel="Save changes"
              lockSku
              disabled={!canWrite}
            />
          </div>

          <Separator />

          <AssetList productId={id} productCategory={product.data.category} />
        </>
      ) : null}
    </div>
  );
}
