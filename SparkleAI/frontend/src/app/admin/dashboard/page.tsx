"use client";

import Link from "next/link";
import { useAuth } from "@/lib/auth/auth-context";
import { useOverviewReport } from "@/hooks/use-analytics";
import { Permission } from "@/lib/auth/permissions";
import { KpiCard } from "@/components/analytics/kpi-card";
import { ErrorState } from "@/components/common/error-state";
import { Button } from "@/components/ui/button";
import { Eye, Layers, ShoppingBag } from "lucide-react";

export default function DashboardOverviewPage() {
  const { user, can } = useAuth();
  const canReadReports = can(Permission.ADMIN_REPORT_READ);
  const overview = useOverviewReport();

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-2xl font-semibold">Welcome back{user?.full_name ? `, ${user.full_name}` : ""}</h1>
        <p className="text-muted-foreground">{user?.email}</p>
      </div>

      {canReadReports && (
        <>
          {overview.isError ? (
            <ErrorState error={overview.error} onRetry={() => overview.refetch()} />
          ) : (
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
              <KpiCard
                label="Try-on sessions (30d)"
                value={overview.data?.total_tryon_sessions}
                icon={Eye}
                isLoading={overview.isLoading}
              />
              <KpiCard
                label="Unique products viewed"
                value={overview.data?.unique_products_viewed}
                icon={ShoppingBag}
                isLoading={overview.isLoading}
              />
              <KpiCard
                label="Event types tracked"
                value={overview.data ? Object.keys(overview.data.event_counts_by_type).length : undefined}
                icon={Layers}
                isLoading={overview.isLoading}
              />
            </div>
          )}
        </>
      )}

      <div className="flex gap-3">
        <Button render={<Link href="/admin/products">Manage products</Link>} />
        {canReadReports && (
          <Button variant="outline" render={<Link href="/admin/analytics">View analytics</Link>} />
        )}
      </div>
    </div>
  );
}
