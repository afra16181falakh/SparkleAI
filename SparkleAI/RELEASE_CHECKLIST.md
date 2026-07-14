# Release Checklist

Run through this before any production deploy of the SparkleAI backend.

## 1. Environment variables that must be set (and reviewed) in production

All settings live in `app/core/config.py`. The ones that must not be left at their `.env.example` defaults:

| Variable | Why it matters in prod |
|---|---|
| `SECRET_KEY` | Signs every JWT. The default (`change-me-in-production`) must never reach prod. See secrets guidance below. |
| `DATABASE_URL` | Must point at the real production Postgres, with credentials injected from a secrets manager, not a literal value in any config file. |
| `S3_ACCESS_KEY_ID` / `S3_SECRET_ACCESS_KEY` | Real bucket credentials. Prefer an IAM role/instance profile over static keys if your host platform supports it. |
| `S3_BUCKET_NAME`, `S3_ENDPOINT_URL`, `S3_PUBLIC_BASE_URL` | Must point at the real production bucket/CDN, not MinIO. |
| `S3_USE_SSL` | Must be `true` in prod. |
| `CORS_ORIGINS` | Must be the actual frontend origin(s), never `["*"]`, once real user data is involved. |
| `ENVIRONMENT` / `DEBUG` | `ENVIRONMENT=production`, `DEBUG=false`. |
| `STOREFRONT_BASE_DOMAIN` | Set this if subdomain-based tenant resolution (`acme.tryon.example.com`) is in use; otherwise storefront/login tenant resolution silently falls back to the `X-Tenant-Slug` header / `?brand=` query param. |
| `ACCESS_TOKEN_EXPIRE_MINUTES` / `REFRESH_TOKEN_EXPIRE_DAYS` | Review the defaults (15 min / 7 days) against your actual risk tolerance — see the JWT revocation limitation below before loosening these. |

## 2. Secrets management

- Never commit `.env` — it's gitignored; only `.env.example` (with placeholder values) should ever be tracked.
- Inject real secrets via your platform's secrets manager (AWS Secrets Manager/SSM Parameter Store, GCP Secret Manager, Vault, Kubernetes Secrets, etc.) as environment variables at deploy time, not baked into the image.
- `SECRET_KEY` rotation invalidates every currently-issued JWT immediately — there is no revocation list, so rotation is effectively "every logged-in user is logged out." Plan rotations accordingly (e.g. a maintenance window, or communicate to users beforehand).
- Rotate `S3_ACCESS_KEY_ID`/`S3_SECRET_ACCESS_KEY` on the schedule your security policy requires; the app reads them fresh from env on each process start (`lru_cache`d `Settings`), so a rotation just needs a restart, not a code change.

## 3. Running migrations on deploy

- `docker/entrypoint.sh` already runs `alembic upgrade head` automatically on every container start (bounded retry, 5 attempts / 3s apart, to absorb the rare case where Postgres reports healthy a moment before it's ready for new connections). A genuine migration failure still aborts startup with a non-zero exit — it is never silently swallowed.
- For a fleet with multiple replicas, prefer running the migration as an explicit one-off release step (a single job/task) **before** rolling out new app instances, rather than relying on N replicas racing to run `alembic upgrade head` concurrently on boot. The entrypoint's retry loop makes concurrent runs tolerable for the current schema, but it's not a substitute for a proper release-step migration once the schema has multiple contributors deploying independently.
- For any future migration that adds a `NOT NULL` column or another long-locking DDL operation on a table that's expected to have real production volume, follow the standard safe pattern instead of a single migration: add the column nullable → backfill in batches → add the `NOT NULL` constraint in a separate migration. The current single migration (`0001_initial_schema.py`) is a fresh-schema creation and doesn't need this, but it's the pattern to follow from migration `0002` onward.

## 4. Rolling back

- `alembic downgrade -1` rolls back one migration. **Check the migration's `downgrade()` function before relying on this in prod** — `0001_initial_schema.py`'s downgrade drops every table, which is correct for a from-scratch initial migration but is a reminder that downgrades in this project are not automatically non-destructive. Future migrations should have downgrades that are genuinely safe to run against a database with real data, or should be treated as forward-only with rollback handled by redeploying the previous application image instead.
- In general, once a migration has run against a database with real user data, prefer rolling back the **application version** (redeploy the previous image) over rolling back the **schema**, unless you've specifically verified the downgrade is non-destructive for that migration.

## 5. Validating health/readiness before flipping traffic

- `GET /health` — liveness only, no dependencies. Use as your orchestrator's liveness probe.
- `GET /health/ready` — checks real DB connectivity (hard failure → non-200) and object storage reachability (best-effort, non-blocking — a storage outage will not fail readiness, it just reports `"storage": "unreachable"` in the body). Use as your orchestrator's readiness probe.
- Before flipping traffic to a new deploy: curl both endpoints directly against the new instance(s) and confirm `200` on `/health` and `{"status": "ready", "database": "connected", ...}` on `/health/ready`.
- Alert on sustained `/health/ready` failures — a `database: "connected"` flip to failure means the app can no longer serve any request that touches the DB (which is nearly all of them).

## 6. Known MVP limitations to account for before/at launch

See the README's "Known MVP limitations" section for the full list (JWT revocation, rate limiting, analytics partitioning). None of these block an initial MVP launch, but each should have an owner and a rough timeline once real traffic starts.
