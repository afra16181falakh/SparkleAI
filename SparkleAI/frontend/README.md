# SparkleAI Frontend

Admin/storefront console for the SparkleAI virtual try-on platform. Next.js 16 (App Router) + TypeScript + Tailwind v4, talking to the FastAPI backend in `../backend`.

## Stack

- Next.js 16 (App Router, Turbopack) · React 19 · TypeScript
- Tailwind CSS v4 (CSS-based config, no `tailwind.config.js`)
- TanStack Query for all server state
- React Hook Form + Zod for forms/validation
- `openapi-fetch` + `openapi-typescript` — fully typed API client generated from the backend's **real, live** OpenAPI schema (see below — not hand-written types)
- shadcn/ui components (built on **Base UI**, not Radix — this shadcn version switched primitives; see "Base UI, not Radix" below)
- Recharts for the analytics dashboard

## Setup

```powershell
npm install
Copy-Item .env.example .env.local   # edit if your backend isn't on localhost:8001
npm run dev
```

Requires the backend running (see `../backend/README.md` — `docker compose up -d --build` from `../backend`, seeded via `docker compose exec backend python -m scripts.seed_data`).

## Environment variables

| Variable | Purpose |
|---|---|
| `NEXT_PUBLIC_API_BASE_URL` | Base URL of the FastAPI backend, no trailing slash (default `http://localhost:8001`). |

## Regenerating API types

The types in `src/lib/api/schema.d.ts` are generated, not hand-written, straight from the backend's own OpenAPI schema — this is the "don't invent backend endpoints" requirement enforced mechanically rather than by discipline. Regenerate after any backend contract change:

```powershell
# with the backend venv active, from ../backend:
python -c "import json; from app.main import app; json.dump(app.openapi(), open('openapi.json','w'), indent=2)"
# then, from frontend/:
Copy-Item ../backend/openapi.json ./openapi.json
npx openapi-typescript ./openapi.json -o ./src/lib/api/schema.d.ts
```

(Equivalently, point `openapi-typescript` at a running backend's `/api/v1/openapi.json` URL directly instead of a dumped file.)

## Base UI, not Radix

This shadcn/ui version scaffolds components on top of **Base UI** (`@base-ui/react`), not Radix. The practical difference that trips people up: there is no `asChild` prop. Composition uses `render`:

```tsx
// Radix-style (does NOT work here)
<Button asChild><Link href="/x">Go</Link></Button>

// Base UI-style (what this codebase uses)
<Button render={<Link href="/x">Go</Link>} />
```

## Project structure

```
src/
  app/                    App Router pages
    login/                Public login page
    (dashboard)/          Route group: sidebar shell + auth guard
      dashboard/          Overview landing page
      products/           List, detail (+ inline edit + assets section)
      analytics/          KPIs, funnel, timeseries
      tryon/              Try-on session start/end instrumentation
    unauthorized/          Full-page 403 (linked explicitly, not auto-redirected to — see below)
    not-found.tsx          App Router's built-in 404 convention
    providers.tsx           QueryClientProvider + AuthProvider + Toaster
  proxy.ts                 Next.js 16's renamed `middleware.ts` — optimistic auth redirect only
  components/
    ui/                    shadcn/ui primitives (Base UI-backed)
    layout/                Sidebar, Topbar
    products/, assets/, analytics/    Feature components
    common/                 EmptyState, ErrorState (used everywhere)
  hooks/                   One file per resource — all server state lives in TanStack Query hooks here
  lib/
    api/                    client.ts (typed fetch + auth/refresh middleware), errors.ts (error-shape
                            normalizer), unwrap.ts, schema.d.ts (generated)
    auth/                   auth-context.tsx (AuthProvider/useAuth), cookies.ts, permissions.ts
```

## Auth flow

1. `POST /api/v1/auth/login` (tenant slug in `X-Tenant-Slug` header) → `{access_token, refresh_token}`, stored in cookies (not localStorage — so `proxy.ts` can do an optimistic check server-side).
2. Every API request via `apiClient` (see `lib/api/client.ts`) attaches `Authorization: Bearer <access_token>` and `X-Tenant-Slug` automatically via middleware.
3. On a `401`, the client transparently calls `POST /auth/refresh` once (de-duplicated across concurrent requests) and retries the original request. If refresh also fails, cookies are cleared and the user is bounced to `/login`.
4. `AuthProvider` (`lib/auth/auth-context.tsx`) wraps `GET /auth/me` in a TanStack Query and exposes `user`, `isAuthenticated`, `can(permission)`, `login()`, `logout()`.
5. `proxy.ts` only checks "is there a token cookie at all" and redirects to `/login` if not — per Next's own docs, Proxy shouldn't carry full session/authz logic, so the real check (is the token actually valid, what can this user do) happens client-side via step 4.

## RBAC

`lib/auth/permissions.ts` mirrors `backend/app/utils/permissions.py`'s permission codes exactly. `useAuth().can(Permission.X)` gates UI (hide/disable buttons, sidebar links) — **this is UX only**, the backend is the only real enforcement point, and every write action can still 403 regardless of what the UI shows (handled — see error handling below).

## Error handling

`lib/api/errors.ts` normalizes two genuinely different error body shapes the backend returns (see `INTEGRATION_NOTES.md` for why) into one `AppError { status, code, message, fieldErrors? }` shape that every hook throws via `lib/api/unwrap.ts`. Components branch on `error.status`:
- `401` → handled globally by the client (refresh-and-retry, or redirect to login)
- `403` → inline toast ("you don't have permission…"); `/unauthorized` exists as a full-page version for direct links
- `404` → inline `ErrorState`/`EmptyState` components
- `409` (e.g. duplicate SKU) → specific inline message
- `422` → field-level errors surfaced next to the relevant form field where possible

## Known gaps / things a teammate should know before extending this

See `INTEGRATION_NOTES.md` for the full list. Short version:
- No server-side filter for "assets by product_id" on the admin `GET /assets` endpoint — the product detail page fetches up to 100 assets and filters client-side. Fine at MVP scale; ask backend for a `product_id` query param if this becomes a real list.
- The try-on sessions page is an internal instrumentation/testing surface (Phase 5 of the brief), not a real camera try-on widget — there isn't one yet.
- No headless browser was available in the environment this was built in, so the login → dashboard → products → upload → analytics flow was verified via typecheck + production build + SSR output inspection + confirming the API contract 1:1 against the backend's live OpenAPI schema, but **not** via an actual interactive click-through. Do that first before treating this as fully proven.
