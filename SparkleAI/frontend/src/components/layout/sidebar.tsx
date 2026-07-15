"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";
import { useAuth } from "@/lib/auth/auth-context";
import { Permission } from "@/lib/auth/permissions";
import { LayoutDashboard, Package, BarChart3, Sparkles } from "lucide-react";

const navItems = [
  { href: "/admin/dashboard", label: "Overview", icon: LayoutDashboard, permission: null },
  { href: "/admin/products", label: "Products", icon: Package, permission: Permission.PRODUCT_READ },
  { href: "/admin/analytics", label: "Analytics", icon: BarChart3, permission: Permission.ADMIN_REPORT_READ },
  { href: "/admin/tryon", label: "Try-on sessions", icon: Sparkles, permission: Permission.TRYON_READ },
] as const;

export function Sidebar() {
  const pathname = usePathname();
  const { can } = useAuth();

  return (
    <aside className="hidden w-60 shrink-0 border-r bg-zinc-50/50 md:flex md:flex-col dark:bg-zinc-950/50">
      <div className="flex h-14 items-center border-b px-4 font-semibold">SparkleAI</div>
      <nav className="flex flex-1 flex-col gap-1 p-2">
        {navItems
          .filter((item) => !item.permission || can(item.permission))
          .map((item) => {
            const Icon = item.icon;
            const active = pathname.startsWith(item.href);
            return (
              <Link
                key={item.href}
                href={item.href}
                className={cn(
                  "flex items-center gap-2 rounded-md px-3 py-2 text-sm font-medium transition-colors",
                  active
                    ? "bg-zinc-900 text-white dark:bg-zinc-100 dark:text-zinc-900"
                    : "text-zinc-700 hover:bg-zinc-200/70 dark:text-zinc-300 dark:hover:bg-zinc-800",
                )}
              >
                <Icon className="size-4" />
                {item.label}
              </Link>
            );
          })}
      </nav>
    </aside>
  );
}
