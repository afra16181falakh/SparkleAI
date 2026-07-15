# Operational Notes

Practical answers to "how do I actually do X" once this is running somewhere real.

## Inspecting analytics events

The `/api/v1/admin/reports/overview|funnel|timeseries` endpoints (tenant-admin/manager/viewer, requires `admin_report:read`) cover the common dashboard shapes. For anything ad hoc, query `analytics_events` directly:

```sql
-- recent events for a tenant
SELECT event_type, occurred_at, session_id, product_id, payload
FROM analytics_events
WHERE tenant_id = '<tenant-uuid>'
ORDER BY occurred_at DESC
LIMIT 50;

-- counts by type over a window
SELECT event_type, count(*)
FROM analytics_events
WHERE tenant_id = '<tenant-uuid>' AND occurred_at BETWEEN '2026-01-01' AND '2026-02-01'
GROUP BY event_type;
```

`analytics_events` is append-only (no `updated_at`) and not partitioned yet — see the model docstring in `app/models/analytics_event.py` for the planned monthly-partition migration once volume passes ~10–50M rows.

## Inspecting audit logs

Every service-layer mutation (`product.create`, `user.login`, `asset.upload_confirmed`, `tenant.update`, `api_key.revoke`, etc.) writes a row via `AuditService.record()` into `audit_logs`, with `before_state`/`after_state` JSON snapshots. There is currently no dedicated API endpoint for reading them back — query directly:

```sql
SELECT action, entity_type, entity_id, actor_user_id, actor_type, before_state, after_state, created_at
FROM audit_logs
WHERE tenant_id = '<tenant-uuid>'
ORDER BY created_at DESC
LIMIT 50;

-- full history for one entity
SELECT action, before_state, after_state, created_at
FROM audit_logs
WHERE entity_type = 'product' AND entity_id = '<product-uuid>'
ORDER BY created_at ASC;
```

## Rotating API keys

API keys are hashed at rest (`hashed_key`, SHA-256) — the raw key is only ever returned once, at creation time, in the `POST /api/v1/api-keys` response. There is no "re-reveal" or "update" endpoint by design.

To rotate a key without downtime for the integration using it:

1. `POST /api/v1/api-keys` (requires `apikey:manage`) — create a new key, capture the raw `api_key` value from the response immediately (it's not retrievable again).
2. Update the consuming system's stored credential to the new key.
3. Once the consuming system confirms it's using the new key, `DELETE /api/v1/api-keys/{old_key_id}` to revoke the old one (`is_active = false`; the row is kept, not deleted, so `audit_logs`/history stay intact).

## Rotating the JWT secret (`SECRET_KEY`)

There is no server-side revocation list — every currently-issued access and refresh token is a bare stateless JWT signed with `SECRET_KEY`. Rotating it:

- Immediately invalidates **every** outstanding access and refresh token (every logged-in user gets a 401 on their next request and must log in again). There is no partial/graceful rotation with the current design.
- Requires no data migration — just update the `SECRET_KEY` env var and restart the app.
- Do this during a maintenance window or with user communication if you have real active sessions; it is not a silent, zero-impact operation like rotating S3 credentials is.

If graceful rotation (old tokens still valid for a grace period) becomes a real requirement, that's the point to introduce a refresh-token revocation list / key-versioning scheme — see the README's "Known MVP limitations."

## Rate limiting (not yet implemented — future design)

There is currently no rate limiting anywhere in this service. The endpoints that would benefit most, in priority order, because they require no authentication at all and are reachable by anyone who can reach the API:

1. `POST /api/v1/analytics/events` and `/analytics/events/batch` — public ingestion, the most likely target for abuse/flooding.
2. `POST /api/v1/tryon/sessions` (start) and `PATCH /api/v1/tryon/sessions/{token}/end` — public, unauthenticated.
3. `GET /api/v1/storefront/*` — public catalog reads.
4. `POST /api/v1/auth/login` and `/auth/superuser-login` — authenticated-attempt endpoints, worth limiting per-IP and/or per-tenant-slug to slow credential stuffing.

Recommended approach when this is implemented: `slowapi` (Starlette/FastAPI-native, backed by `limits`) with a Redis backend for multi-instance consistency (an in-memory limiter only works correctly with a single process/replica). Scope limits per-tenant where a tenant identifier is already resolved (storefront/analytics/try-on endpoints all resolve a `tenant_id` before doing any work — see `app/dependencies/tenant.py`), and per-IP for `/auth/login` where no tenant is known yet at the point the limiter would need to run.
