"use client";

import { useState } from "react";
import { toast } from "sonner";
import { useTryonSessions, useStartTryonSession, useEndTryonSession } from "@/hooks/use-tryon";
import { useProducts } from "@/hooks/use-products";
import { authCookies } from "@/lib/auth/cookies";
import { EmptyState } from "@/components/common/empty-state";
import { ErrorState } from "@/components/common/error-state";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Skeleton } from "@/components/ui/skeleton";
import { Sparkles } from "lucide-react";
import { isAppError } from "@/lib/api/errors";

/**
 * Internal testing/instrumentation surface for the try-on session lifecycle
 * (Phase 5 of the brief) — there's no real camera try-on widget yet, so this
 * exercises the same public start/end endpoints a future one would call,
 * and lets the team see session records land and end idempotently.
 */
export default function TryonSessionsPage() {
  const [selectedProduct, setSelectedProduct] = useState<string>("");
  const [activeToken, setActiveToken] = useState<string | null>(null);

  const products = useProducts({ page_size: 100, status: "active" });
  const sessions = useTryonSessions({ page_size: 20 });
  const startSession = useStartTryonSession();
  const endSession = useEndTryonSession();

  const tenantSlug = authCookies.getTenantSlug();

  async function handleStart() {
    if (!tenantSlug) {
      toast.error("No tenant slug found — please log in again");
      return;
    }
    try {
      const session = await startSession.mutateAsync({ tenantSlug, productId: selectedProduct || undefined });
      setActiveToken(session.session_token);
      toast.success("Session started");
    } catch (error) {
      toast.error(isAppError(error) ? error.message : "Failed to start session");
    }
  }

  async function handleEnd() {
    if (!tenantSlug || !activeToken) return;
    try {
      await endSession.mutateAsync({ tenantSlug, sessionToken: activeToken });
      toast.success("Session ended");
      setActiveToken(null);
    } catch (error) {
      toast.error(isAppError(error) ? error.message : "Failed to end session");
    }
  }

  return (
    <div className="flex flex-col gap-6">
      <h1 className="text-2xl font-semibold">Try-on sessions</h1>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Start a test session</CardTitle>
          <CardDescription>
            Exercises the same public start/end endpoints the real try-on widget will call.
          </CardDescription>
        </CardHeader>
        <CardContent className="flex flex-wrap items-end gap-3">
          <Select value={selectedProduct} onValueChange={(v) => setSelectedProduct(v ?? "")} disabled={!!activeToken}>
            <SelectTrigger className="w-64">
              <SelectValue placeholder="Product (optional)" />
            </SelectTrigger>
            <SelectContent>
              {products.data?.items.map((p) => (
                <SelectItem key={p.id} value={p.id}>
                  {p.name}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>

          {activeToken ? (
            <Button variant="destructive" onClick={handleEnd} disabled={endSession.isPending}>
              {endSession.isPending ? "Ending…" : `End session (${activeToken.slice(0, 8)}…)`}
            </Button>
          ) : (
            <Button onClick={handleStart} disabled={startSession.isPending}>
              {startSession.isPending ? "Starting…" : "Start session"}
            </Button>
          )}
        </CardContent>
      </Card>

      {sessions.isLoading ? (
        <Skeleton className="h-48 w-full" />
      ) : sessions.isError ? (
        <ErrorState error={sessions.error} onRetry={() => sessions.refetch()} />
      ) : sessions.data?.items.length === 0 ? (
        <EmptyState icon={Sparkles} title="No try-on sessions yet" description="Start one above to see it appear here." />
      ) : (
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Token</TableHead>
              <TableHead>Device</TableHead>
              <TableHead>Status</TableHead>
              <TableHead>Started</TableHead>
              <TableHead>Duration</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {sessions.data?.items.map((s) => (
              <TableRow key={s.id}>
                <TableCell className="font-mono text-xs">{s.session_token.slice(0, 12)}…</TableCell>
                <TableCell>{s.device_type ?? "—"}</TableCell>
                <TableCell>
                  <Badge variant={s.status === "active" ? "default" : "secondary"} className="capitalize">
                    {s.status}
                  </Badge>
                </TableCell>
                <TableCell className="text-sm text-muted-foreground">
                  {new Date(s.started_at).toLocaleString()}
                </TableCell>
                <TableCell>{s.duration_seconds != null ? `${s.duration_seconds}s` : "—"}</TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      )}
    </div>
  );
}
