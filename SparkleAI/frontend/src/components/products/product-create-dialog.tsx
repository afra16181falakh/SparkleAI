"use client";

import { useState } from "react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { ProductForm, type ProductFormValues } from "@/components/products/product-form";
import { useCreateProduct } from "@/hooks/use-products";
import { isAppError } from "@/lib/api/errors";
import { Plus } from "lucide-react";

export function ProductCreateDialog() {
  const [open, setOpen] = useState(false);
  const createProduct = useCreateProduct();

  async function handleSubmit(values: ProductFormValues) {
    try {
      await createProduct.mutateAsync({
        sku: values.sku,
        name: values.name,
        description: values.description || undefined,
        category: values.category,
        price: values.price,
        currency: "USD",
        status: values.status,
      });
      toast.success(`Product "${values.name}" created`);
      setOpen(false);
    } catch (error) {
      if (isAppError(error) && error.status === 409) {
        toast.error(`SKU "${values.sku}" is already in use for this tenant`);
      } else if (isAppError(error)) {
        toast.error(error.message);
      } else {
        toast.error("Failed to create product");
      }
    }
  }

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger
        render={
          <Button>
            <Plus className="size-4" />
            New product
          </Button>
        }
      />
      <DialogContent className="sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>Create product</DialogTitle>
        </DialogHeader>
        <ProductForm onSubmit={handleSubmit} submitLabel="Create product" />
      </DialogContent>
    </Dialog>
  );
}
