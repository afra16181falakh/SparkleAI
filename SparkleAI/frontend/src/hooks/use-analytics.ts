import { useMutation, useQuery } from "@tanstack/react-query";
import { apiClient } from "@/lib/api/client";
import { unwrap } from "@/lib/api/unwrap";
import type { components } from "@/lib/api/schema";

type AnalyticsEventIngestRequest = components["schemas"]["AnalyticsEventIngestRequest"];

export interface ReportRange {
  date_from?: string;
  date_to?: string;
}

export function useOverviewReport(range: ReportRange = {}) {
  return useQuery({
    queryKey: ["admin-reports", "overview", range],
    queryFn: async () =>
      unwrap(await apiClient.GET("/api/v1/admin/reports/overview", { params: { query: range } })),
  });
}

export function useFunnelReport(range: ReportRange = {}) {
  return useQuery({
    queryKey: ["admin-reports", "funnel", range],
    queryFn: async () =>
      unwrap(await apiClient.GET("/api/v1/admin/reports/funnel", { params: { query: range } })),
  });
}

export function useTimeseriesReport(range: ReportRange = {}) {
  return useQuery({
    queryKey: ["admin-reports", "timeseries", range],
    queryFn: async () =>
      unwrap(await apiClient.GET("/api/v1/admin/reports/timeseries", { params: { query: range } })),
  });
}

/** Public, unauthenticated ingestion — used by the try-on
 * instrumentation layer and available for any future storefront widget. */
export function useIngestAnalyticsEvent() {
  return useMutation({
    mutationFn: async (params: { tenantSlug: string; event: AnalyticsEventIngestRequest }) =>
      unwrap(
        await apiClient.POST("/api/v1/analytics/events", {
          params: { header: { "X-Tenant-Slug": params.tenantSlug } },
          body: params.event,
        }),
      ),
  });
}
