"use client";

import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import type { components } from "@/lib/api/schema";

type FunnelReportOut = components["schemas"]["FunnelReportOut"];

const LABELS: Record<string, string> = {
  tryon_started: "Try-on started",
  product_viewed: "Product viewed",
  asset_loaded: "Asset loaded",
  add_to_cart: "Added to cart",
  purchase_attributed: "Purchase",
};

export function FunnelChart({ data }: { data: FunnelReportOut }) {
  const chartData = data.steps.map((step) => ({
    step: LABELS[step.event_type] ?? step.event_type,
    count: step.count,
  }));

  return (
    <ResponsiveContainer width="100%" height={280}>
      <BarChart data={chartData} layout="vertical" margin={{ left: 24 }}>
        <CartesianGrid strokeDasharray="3 3" horizontal={false} />
        <XAxis type="number" allowDecimals={false} />
        <YAxis type="category" dataKey="step" width={120} tick={{ fontSize: 12 }} />
        <Tooltip />
        <Bar dataKey="count" fill="var(--color-chart-1, #6366f1)" radius={[0, 4, 4, 0]} />
      </BarChart>
    </ResponsiveContainer>
  );
}
