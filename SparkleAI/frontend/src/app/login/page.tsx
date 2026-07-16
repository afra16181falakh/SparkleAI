"use client";

import { Suspense, useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useRouter, useSearchParams } from "next/navigation";
import { toast } from "sonner";
import { Sparkles } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useAuth } from "@/lib/auth/auth-context";
import { isAppError } from "@/lib/api/errors";

const loginSchema = z.object({
  tenantSlug: z
    .string()
    .min(1, "Tenant slug is required")
    .regex(/^[a-z0-9-]+$/, "Lowercase letters, numbers, and hyphens only"),
  email: z.email("Enter a valid email address"),
  password: z.string().min(1, "Password is required"),
});

type LoginForm = z.infer<typeof loginSchema>;

// Demo credentials from backend/scripts/seed_data.py — real seeded values,
// not invented. The chips below just autofill them for convenience.
const DEMO_CREDENTIALS = { tenantSlug: "demo", email: "admin@demo.sparkleai.dev", password: "ChangeMe123!" };

export default function LoginPage() {
  return (
    <Suspense fallback={null}>
      <LoginPageInner />
    </Suspense>
  );
}

function LoginPageInner() {
  const { login } = useAuth();
  const router = useRouter();
  const searchParams = useSearchParams();
  const [serverError, setServerError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    setValue,
    formState: { errors, isSubmitting },
  } = useForm<LoginForm>({ resolver: zodResolver(loginSchema) });

  function fillDemoCredentials() {
    setValue("tenantSlug", DEMO_CREDENTIALS.tenantSlug, { shouldValidate: true });
    setValue("email", DEMO_CREDENTIALS.email, { shouldValidate: true });
    setValue("password", DEMO_CREDENTIALS.password, { shouldValidate: true });
  }

  async function onSubmit(values: LoginForm) {
    setServerError(null);
    try {
      await login(values);
      toast.success("Logged in");
      router.push(searchParams.get("from") || "/admin/dashboard");
    } catch (error) {
      if (isAppError(error)) {
        setServerError(error.message);
      } else {
        setServerError("Something went wrong. Please try again.");
      }
    }
  }

  return (
    <div className="grid min-h-screen flex-1 grid-cols-1 lg:grid-cols-2">
      {/* Left: muted jewelry lifestyle image, hidden on small screens */}
      <div className="relative hidden overflow-hidden bg-brown-deep lg:block">
        <div
          className="absolute inset-0 bg-cover bg-center opacity-40"
          style={{
            backgroundImage:
              "url(https://images.unsplash.com/photo-1573408301185-9146fe634ad0?w=1400&q=80&auto=format&fit=crop)",
          }}
        />
        <div className="absolute inset-0 bg-gradient-to-t from-brown-deep via-brown-deep/60 to-brown-deep/20" />
        <div className="relative flex h-full flex-col justify-end p-12 text-ivory">
          <span className="mb-4 inline-flex w-fit items-center gap-1.5 rounded-full border border-gold/40 bg-black/20 px-3 py-1 text-xs font-medium tracking-wide text-gold">
            <Sparkles className="size-3.5" /> SparkleAI Admin
          </span>
          <h1 className="font-display max-w-md text-4xl font-semibold leading-tight">
            Manage your collection, beautifully.
          </h1>
          <p className="mt-3 max-w-sm text-sm text-ivory/70">
            Products, assets, try-on sessions and analytics — one console for your entire storefront.
          </p>
        </div>
      </div>

      {/* Right: login form */}
      <div className="flex flex-1 items-center justify-center bg-background p-6 sm:p-10">
        <div className="w-full max-w-sm">
          <div className="mb-8 flex flex-col gap-1.5 lg:hidden">
            <span className="font-display text-2xl font-semibold text-brown-deep">SparkleAI</span>
          </div>

          <div className="mb-8">
            <h2 className="font-display text-2xl font-semibold text-brown-deep sm:text-3xl">Sign in</h2>
            <p className="mt-1.5 text-sm text-muted-foreground">Enter your brand slug and credentials to continue.</p>
          </div>

          <form onSubmit={handleSubmit(onSubmit)} className="flex flex-col gap-4" noValidate>
            <div className="flex flex-col gap-1.5">
              <Label htmlFor="tenantSlug">Tenant slug</Label>
              <Input
                id="tenantSlug"
                placeholder="demo"
                autoComplete="organization"
                className="transition-colors focus-visible:ring-gold/50"
                {...register("tenantSlug")}
              />
              {errors.tenantSlug && <p className="text-sm text-destructive">{errors.tenantSlug.message}</p>}
            </div>

            <div className="flex flex-col gap-1.5">
              <Label htmlFor="email">Email</Label>
              <Input
                id="email"
                type="email"
                autoComplete="email"
                className="transition-colors focus-visible:ring-gold/50"
                {...register("email")}
              />
              {errors.email && <p className="text-sm text-destructive">{errors.email.message}</p>}
            </div>

            <div className="flex flex-col gap-1.5">
              <Label htmlFor="password">Password</Label>
              <Input
                id="password"
                type="password"
                autoComplete="current-password"
                className="transition-colors focus-visible:ring-gold/50"
                {...register("password")}
              />
              {errors.password && <p className="text-sm text-destructive">{errors.password.message}</p>}
            </div>

            {serverError && (
              <p className="rounded-md bg-destructive/10 px-3 py-2 text-sm text-destructive">{serverError}</p>
            )}

            <Button type="submit" disabled={isSubmitting} className="mt-2 h-10">
              {isSubmitting ? "Signing in…" : "Sign in"}
            </Button>
          </form>

          <div className="mt-6 flex flex-col gap-2 border-t border-border/70 pt-6">
            <p className="text-xs font-medium text-muted-foreground">Demo credentials</p>
            <button
              type="button"
              onClick={fillDemoCredentials}
              className="flex w-fit items-center gap-2 rounded-full border border-gold/40 bg-champagne/40 px-3 py-1.5 text-xs font-medium text-brown-deep transition-colors hover:bg-champagne/70"
            >
              <Sparkles className="size-3.5 text-gold-deep" />
              Fill demo admin credentials
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
