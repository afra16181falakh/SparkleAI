import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "@/lib/api/client";
import { unwrap } from "@/lib/api/unwrap";
import type { components } from "@/lib/api/schema";

type ProductCreate = components["schemas"]["ProductCreate"];
type ProductUpdate = components["schemas"]["ProductUpdate"];

type ProductCategory = components["schemas"]["ProductCategory"];
type ProductStatus = components["schemas"]["ProductStatus"];

export interface ProductFilters {
  page?: number;
  page_size?: number;
  category?: ProductCategory;
  status?: ProductStatus;
  search?: string;
}

export function useProducts(filters: ProductFilters = {}) {
  return useQuery({
    queryKey: ["products", filters],
    queryFn: async () =>
      unwrap(
        await apiClient.GET("/api/v1/products", {
          params: { query: filters },
        }),
      ),
  });
}

export function useProduct(productId: string | undefined) {
  return useQuery({
    queryKey: ["products", productId],
    queryFn: async () =>
      unwrap(
        await apiClient.GET("/api/v1/products/{product_id}", {
          params: { path: { product_id: productId! } },
        }),
      ),
    enabled: !!productId,
  });
}

export function useCreateProduct() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (payload: ProductCreate) =>
      unwrap(await apiClient.POST("/api/v1/products", { body: payload })),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["products"] });
    },
  });
}

export function useUpdateProduct(productId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (payload: ProductUpdate) =>
      unwrap(
        await apiClient.PATCH("/api/v1/products/{product_id}", {
          params: { path: { product_id: productId } },
          body: payload,
        }),
      ),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["products"] });
    },
  });
}

export function useDeleteProduct() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (productId: string) =>
      unwrap(
        await apiClient.DELETE("/api/v1/products/{product_id}", {
          params: { path: { product_id: productId } },
        }),
      ),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["products"] });
    },
  });
}
