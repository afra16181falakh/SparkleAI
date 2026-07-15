# Integration Notes

What a backend or frontend teammate needs to know about how these two sides actually fit together, written from directly inspecting the backend source (`../backend/app`) and its live OpenAPI schema — not assumptions.

## Auth flow (concrete)

- `POST /api/v1/auth/login` — body `{email, password}`, tenant resolved **only** from the `X-Tenant-Slug` header (or subdomain, or `?brand=`, in that priority order — see `backend/app/dependencies/tenant.py::get_tenant_slug_from_request`). Never from the request body. Returns `{access_token, refresh_token, token_type}`.
- `POST /api/v1/auth/refresh` — body `{refresh_token}` → `{access_token, token_type}`. No new refresh token is issued (refresh tokens are long-lived, 7 days by default).
- `GET /api/v1/auth/me` — requires `Authorization: Bearer`, returns `{id, tenant_id, email, full_name, is_superuser, permissions[]}`. This is the frontend's single source of truth for "who is this and what can they do" — there is no separate `/whoami`-style tenant-context endpoint.
- `POST /api/v1/auth/logout` — returns 204, but per the backend's own docs this is **purely a client-side instruction**. JWTs are stateless with no revocation list; this endpoint does nothing server-side. The frontend must actually discard its cookies — which it does (see `useAuth().logout()`).
- Tokens: access token 15 min TTL, refresh token 7 days (both from `backend/app/core/config.py` defaults). The frontend's cookie lifetimes are set longer than that on purpose — the actual gate is the JWT's own `exp` claim, checked server-side on every request.

## Two error body shapes — a real contract gap

This is the sharpest edge in the contract and worth flagging explicitly, per "if a contract is unclear, stop and identify the exact gap":

- **FastAPI's own request-validation errors** (malformed JSON body, missing required field, wrong type before a route body even runs): `{"detail": [{"loc": [...], "msg": "...", "type": "..."}]}`. This shape **is** documented in the generated OpenAPI schema as `HTTPValidationError`.
- **This app's own domain exceptions** (`NotFoundError`, `ConflictError`, `PermissionDeniedError`, `InvalidCredentialsError`, `UnprocessableEntityError` — registered in `backend/app/middleware/error_handler.py` via `add_exception_handler`): `{"error": {"code": "...", "message": "..."}}`. FastAPI does **not** reflect custom exception handlers in its generated OpenAPI schema (confirmed — grepped the generated `schema.d.ts` for `ErrorResponse`/`ErrorDetail`, neither exists), so `openapi-fetch`'s types have no idea this shape exists at all.

In practice this means: a 409 (duplicate SKU), a 403 (permission denied), a 404 (not found), and the backend's own 422s (e.g. dangling FK on an analytics event) all come back in the **first, undocumented** shape, while only FastAPI's automatic request-body-validation 422s use the **documented** shape. `lib/api/errors.ts` handles both defensively at runtime rather than trusting the generated types for error bodies — this was necessary, not optional.

**Recommendation for backend**: either document the domain error shape via `responses={...}` on each route (verbose, but makes the OpenAPI schema accurate), or standardize on one shape for both cases (simpler, but is itself a small backend change). Neither is done yet.

## Endpoints this frontend actually consumes

| Area | Endpoints |
|---|---|
| Auth | `POST /auth/login`, `POST /auth/refresh`, `GET /auth/me`, `POST /auth/logout` |
| Products | `GET/POST /products`, `GET/PATCH/DELETE /products/{id}` |
| Assets | `GET/POST /assets`, `PATCH /assets/{id}` |
| Uploads | `POST /uploads/presign`, `POST /uploads/confirm` (presign-put exists server-side but isn't used by this UI — it's for programmatic/API-key clients per the backend's own design) |
| Try-on sessions | `GET /tryon/sessions` (admin list), `POST /tryon/sessions` + `PATCH /tryon/sessions/{token}/end` (public, instrumentation page) |
| Analytics | `POST /analytics/events` (public, used by the try-on instrumentation page) |
| Admin reporting | `GET /admin/reports/overview\|funnel\|timeseries` |

Not consumed by this frontend (exist on the backend, out of scope for this MVP pass): tenant management (`/tenants/*`), user/role management (`/users/*`, `/roles`), API keys (`/api-keys/*`), product variants, storefront endpoints. All are visible in `schema.d.ts` if a future phase needs them — no backend work required to add that UI.

## Tenant / RBAC assumptions

- **Tenant scoping for authenticated requests comes only from the JWT claim**, never from a client-supplied value — confirmed directly in `backend/app/dependencies/tenant.py` and by the backend's own test suite (`test_jwt_tenant_binding_ignores_client_supplied_header`). The frontend's `X-Tenant-Slug` header (attached to every request by the API client middleware) is only actually load-bearing for the **public/unauthenticated** endpoints (login, storefront, try-on start/end, analytics ingest) — it's silently ignored on authenticated tenant-scoped routes. This is correct, intentional backend behavior, not a frontend bug to route around.
- **Permission codes** (`tenant:read`, `product:write`, etc.) are mirrored 1:1 in `lib/auth/permissions.ts` from `backend/app/utils/permissions.py`. Three system roles exist server-side: `tenant_admin` (all permissions), `tenant_manager` (product/asset/upload/tryon/analytics, no user/role management), `tenant_viewer` (read-only across the board). The frontend never invents a permission code that doesn't exist backend-side.
- **Superusers** (`tenant_id: null`) can't use tenant-scoped write routes (`require_tenant_scope` 403s them) — the frontend's product-create flow will 403 for a superuser by design; this isn't wired into a dedicated superuser console in this MVP pass.

## Known backend limitations (carried over verbatim from the backend's own README)

- No JWT revocation list — logout is client-side only, `SECRET_KEY` rotation logs everyone out simultaneously.
- No rate limiting on any endpoint, including the public unauthenticated ones this frontend calls (analytics ingest, try-on start/end).
- `analytics_events` isn't partitioned yet — fine at current scale, a future concern at high volume, not something the frontend needs to account for.

## Frontend-side gaps worth fixing next

- **No `product_id` filter on `GET /assets`** (admin list) — the product detail page fetches up to 100 assets and filters client-side (`useAssetsForProduct` in `hooks/use-assets.ts`). Works fine at MVP scale; will need a real backend query param if any tenant has meaningfully more than ~100 assets total.
- **No interactive browser verification was possible** in the environment this was built in (no headless browser tool available) — build, typecheck, lint, and SSR output were all verified clean, and the API integration is typed directly against the backend's live OpenAPI schema, but nobody has actually clicked through login → create product → upload → analytics in a real browser yet. Do that before calling this done.
- **Try-on session instrumentation page** (`/tryon`) is exactly that — instrumentation for QA/demo purposes, calling the same public start/end endpoints a real camera try-on widget would. It is not the real try-on experience; that's a separate, not-yet-scoped piece of frontend work.
