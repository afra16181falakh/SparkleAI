import Link from "next/link";
import { Button } from "@/components/ui/button";
import { ShieldAlert } from "lucide-react";

/**
 * Linked to explicitly where a whole page (not just one action) requires a
 * permission the user doesn't have. Most single-action 403s (e.g. a viewer
 * clicking a write action) are surfaced as inline toasts instead — see
 * INTEGRATION_NOTES.md for the reasoning.
 */
export default function UnauthorizedPage() {
  return (
    <div className="flex flex-1 flex-col items-center justify-center gap-4 p-6 text-center">
      <ShieldAlert className="size-10 text-muted-foreground" />
      <div>
        <h1 className="text-xl font-semibold">You don&apos;t have access to this</h1>
        <p className="text-muted-foreground">Your role doesn&apos;t include the permission this page requires.</p>
      </div>
      <Button render={<Link href="/admin/dashboard">Back to dashboard</Link>} />
    </div>
  );
}
