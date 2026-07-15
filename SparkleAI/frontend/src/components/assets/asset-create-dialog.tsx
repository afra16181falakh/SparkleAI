"use client";

import { useState } from "react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { useCreateAsset } from "@/hooks/use-assets";
import { isAppError } from "@/lib/api/errors";
import { Plus } from "lucide-react";
import type { components } from "@/lib/api/schema";

type ProductCategory = components["schemas"]["ProductCategory"];
const CATEGORIES: ProductCategory[] = ["necklace", "earring", "ring", "bracelet", "bangle"];

export function AssetCreateDialog({ productId, defaultCategory }: { productId: string; defaultCategory: ProductCategory }) {
  const [open, setOpen] = useState(false);
  const [category, setCategory] = useState<ProductCategory>(defaultCategory);
  const createAsset = useCreateAsset();

  async function handleCreate() {
    try {
      await createAsset.mutateAsync({ product_id: productId, category });
      toast.success("Asset created — now upload its GLB file");
      setOpen(false);
    } catch (error) {
      toast.error(isAppError(error) ? error.message : "Failed to create asset");
    }
  }

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger
        render={
          <Button variant="outline" size="sm">
            <Plus className="size-4" />
            Add asset
          </Button>
        }
      />
      <DialogContent className="sm:max-w-sm">
        <DialogHeader>
          <DialogTitle>New try-on asset</DialogTitle>
        </DialogHeader>
        <div className="flex flex-col gap-4">
          <div className="flex flex-col gap-1.5">
            <Label>Category</Label>
            <Select value={category} onValueChange={(v) => setCategory(v as ProductCategory)}>
              <SelectTrigger>
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {CATEGORIES.map((c) => (
                  <SelectItem key={c} value={c}>
                    {c}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
          <p className="text-sm text-muted-foreground">
            This creates the asset record first; you&apos;ll upload its GLB model right after.
          </p>
          <Button onClick={handleCreate} disabled={createAsset.isPending} className="self-end">
            {createAsset.isPending ? "Creating…" : "Create asset"}
          </Button>
        </div>
      </DialogContent>
    </Dialog>
  );
}
