"use client";

import { useState } from "react";
import { useOverviewReport, useFunnelReport, useTimeseriesReport, type ReportRange } from "@/hooks/use-analytics";
import { KpiCard } from "@/components/analytics/kpi-card";
import { FunnelChart } from "@/components/analytics/funnel-chart";
import { TimeseriesChart } from "@/components/analytics/timeseries-chart";
import { ErrorState } from "@/components/common/error-state";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Eye, ShoppingBag } from "lucide-react";

function toDateInputValue(date: Date) {
  return date.toISOString().slice(0, 10);
}

export default function AnalyticsPage() {
  const [dateFrom, setDateFrom] = useState(() => {
    const d = new Date();
    d.setDate(d.getDate() - 30);
    return toDateInputValue(d);
  });
  const [dateTo, setDateTo] = useState(() => toDateInputValue(new Date()));

  const range: ReportRange = {
    date_from: dateFrom ? new Date(dateFrom).toISOString() : undefined,
    date_to: dateTo ? new Date(dateTo).toISOString() : undefined,
  };

  const overview = useOverviewReport(range);
  const funnel = useFunnelReport(range);
  const timeseries = useTimeseriesReport(range);

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <h1 className="text-2xl font-semibold">Analytics</h1>
        <div className="flex items-end gap-3">
          <div className="flex flex-col gap-1.5">
            <Label htmlFor="date_from" className="text-xs">
              From
            </Label>
            <Input id="date_from" type="date" value={dateFrom} onChange={(e) => setDateFrom(e.target.value)} />
          </div>
          <div className="flex flex-col gap-1.5">
            <Label htmlFor="date_to" className="text-xs">
              To
            </Label>
            <Input id="date_to" type="date" value={dateTo} onChange={(e) => setDateTo(e.target.value)} />
          </div>
        </div>
      </div>

      {overview.isError ? (
        <ErrorState error={overview.error} onRetry={() => overview.refetch()} />
      ) : (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
          <KpiCard label="Try-on sessions" value={overview.data?.total_tryon_sessions} icon={Eye} isLoading={overview.isLoading} />
          <KpiCard
            label="Unique products viewed"
            value={overview.data?.unique_products_viewed}
            icon={ShoppingBag}
            isLoading={overview.isLoading}
          />
          {overview.data &&
            Object.entries(overview.data.event_counts_by_type).map(([type, count]) => (
              <KpiCard key={type} label={type.replace(/_/g, " ")} value={count} />
            ))}
        </div>
      )}

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Conversion funnel</CardTitle>
          </CardHeader>
          <CardContent>
            {funnel.isError ? (
              <ErrorState error={funnel.error} onRetry={() => funnel.refetch()} />
            ) : funnel.isLoading ? (
              <p className="py-12 text-center text-sm text-muted-foreground">Loading…</p>
            ) : funnel.data ? (
              <FunnelChart data={funnel.data} />
            ) : null}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-base">Events over time</CardTitle>
          </CardHeader>
          <CardContent>
            {timeseries.isError ? (
              <ErrorState error={timeseries.error} onRetry={() => timeseries.refetch()} />
            ) : timeseries.isLoading ? (
              <p className="py-12 text-center text-sm text-muted-foreground">Loading…</p>
            ) : timeseries.data ? (
              <TimeseriesChart data={timeseries.data} />
            ) : null}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
