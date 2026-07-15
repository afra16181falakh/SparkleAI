"use client";

import { Line, LineChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import type { components } from "@/lib/api/schema";

type TimeseriesReportOut = components["schemas"]["TimeseriesReportOut"];

const COLORS = ["#6366f1", "#22c55e", "#f59e0b", "#ef4444", "#06b6d4", "#a855f7"];

/** Pivots the backend's flat (day, event_type, count) rows into one row per
 * day with a column per event_type — the shape Recharts' <Line> series need. */
function pivotByDay(points: TimeseriesReportOut["points"]) {
  const byDay = new Map<string, Record<string, number | string>>();
  const eventTypes = new Set<string>();

  for (const point of points) {
    eventTypes.add(point.event_type);
    const row = byDay.get(point.day) ?? { day: point.day };
    row[point.event_type] = point.count;
    byDay.set(point.day, row);
  }

  return {
    rows: Array.from(byDay.values()).sort((a, b) => String(a.day).localeCompare(String(b.day))),
    eventTypes: Array.from(eventTypes),
  };
}

export function TimeseriesChart({ data }: { data: TimeseriesReportOut }) {
  const { rows, eventTypes } = pivotByDay(data.points);

  if (rows.length === 0) {
    return <p className="py-12 text-center text-sm text-muted-foreground">No events in this range yet.</p>;
  }

  return (
    <ResponsiveContainer width="100%" height={280}>
      <LineChart data={rows}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="day" tick={{ fontSize: 12 }} />
        <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
        <Tooltip />
        <Legend />
        {eventTypes.map((eventType, i) => (
          <Line
            key={eventType}
            type="monotone"
            dataKey={eventType}
            stroke={COLORS[i % COLORS.length]}
            strokeWidth={2}
            dot={false}
          />
        ))}
      </LineChart>
    </ResponsiveContainer>
  );
}
