# SparkleAI Try-On Platform — Backend

Multi-tenant FastAPI backend for a jewellery virtual try-on SaaS platform. Handles brand/tenant management, auth & RBAC, product/asset catalog, GLB asset storage references, try-on session records, analytics ingestion, and admin reporting. Real-time AR/3D rendering happens entirely on the frontend — this service is platform APIs only.

## Stack

FastAPI · Python 3.11 · PostgreSQL 16 · SQLAlchemy 2.x (async) · Alembic · Pydantic v2 · S3-compatible storage (AWS S3 / Cloudflare R2 / MinIO) · JWT auth · Docker Compose

## Quick start (Docker Compose — recommended)

```powershell
Copy-Item .env.example .env
docker compose up -d --build
```

This starts Postgres, MinIO (+ a one-shot bucket-init job), and the API. The backend container's entrypoint runs `alembic upgrade head` automatically before starting uvicorn — migrations are never a separate manual step in this flow.

Check it's up:

```powershell
curl http://localhost:8001/health
curl http://localhost:8001/health/ready
```

Interactive API docs: http://localhost:8001/api/v1/docs

Seed a demo tenant + admin user:

```powershell
docker compose exec backend python -m scripts.seed_data
```

This prints the demo tenant slug, admin email, and password to log in with.

## Local dev without Docker (host-based)

Requires a running Postgres 16 reachable at the `DATABASE_URL` in your `.env` (defaults to `localhost:5432`), and S3-compatible storage if you want uploads to work.

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt        # runtime deps
pip install -r requirements-dev.txt     # + pytest/httpx/moto/ruff (re-installs requirements.txt too)
Copy-Item .env.example .env
alembic upgrade head
uvicorn app.main:app --reload --port 8001
```

Sanity-check the install before relying on it — import the app directly and confirm it doesn't blow up on a version mismatch:

```powershell
python -c "from app.main import app; print(len(app.routes), 'routes loaded')"
```

**Dependency pin status (verified 2026-07-13):** a clean venv built from `requirements.txt` + `requirements-dev.txt` installs versions that exactly match every pin (FastAPI 0.115.0, SQLAlchemy 2.0.35, Starlette 0.38.6, etc.) and the app imports and serves `/health` successfully against that exact set. If your installed versions ever drift from these pins (e.g. from a global `pip install --upgrade` or a stale venv carried over from another machine), rebuild the venv from scratch rather than debugging around it — see [CONTRIBUTING.md](CONTRIBUTING.md).

## Running migrations

```powershell
# Inside the running compose stack (recommended — correct network/DB config already):
docker compose exec backend alembic upgrade head

# Roll back one revision:
docker compose exec backend alembic downgrade -1

# Generate a new migration after changing models:
docker compose exec backend alembic revision --autogenerate -m "describe the change"
```

The Docker image's entrypoint (`docker/entrypoint.sh`) already runs `alembic upgrade head` on every container start, with a bounded retry (5 attempts, 3s apart) to absorb the rare case where Postgres reports healthy a moment before it's fully ready for new connections. A genuine migration failure (bad SQL, conflicting revision) still exits non-zero and aborts startup — it is never silently swallowed.

## Verifying the database directly

```powershell
docker compose exec postgres psql -U sparkleai -d sparkleai -c "\dt"
docker compose exec postgres psql -U sparkleai -d sparkleai -c "\d products"
```

## Project layout

```
app/
  core/          settings, JWT/password/API-key helpers, domain exceptions, logging
  db/            declarative Base, tenant/timestamp mixins, async engine/session
  models/        SQLAlchemy 2.x models (one file per entity)
  schemas/       Pydantic request/response models
  repositories/  the only layer that writes SQL — every method takes tenant_id explicitly
  services/      business logic, permission checks, audit logging, orchestration
  dependencies/  DB session, JWT/API-key auth, tenant context, RBAC guards
  api/v1/        routers, grouped under /api/v1
  storage/       S3-compatible client, presigned POST/PUT, key builder
  middleware/    request-ID propagation, structured error responses
  utils/         enums, permission catalog
alembic/         migration environment + versioned migrations
scripts/         seed_data.py
docker/          entrypoint.sh
```

## Multi-tenancy model

Shared database, shared schema, `tenant_id` on every tenant-owned table. Tenant scoping is enforced in the repository layer, not trusted from the client — every repository method that touches a tenant-owned table requires `tenant_id` as an explicit parameter, and there is no "get by id" method that skips it.

Two distinct tenant-resolution paths:
- **Authenticated (JWT or API key)** — `app.dependencies.tenant.get_tenant_context`. `tenant_id` comes from the JWT claim (cross-checked against the user's current `tenant_id` on every request) or from the API key's own `tenant_id`. Never from a client-supplied value in the request body/path.
- **Public storefront** — `app.dependencies.tenant.get_public_tenant_context`. Resolves the brand from subdomain → `X-Tenant-Slug` header → `?brand=` query param, in that order. Used for storefront catalog reads, try-on session start/end, and analytics ingestion, none of which require a login.

## Auth flow

- `POST /api/v1/auth/login` — tenant-scoped login (tenant resolved the same way as the public storefront: subdomain/header/query). Returns an access + refresh JWT pair.
- `POST /api/v1/auth/superuser-login` — platform-level login, not tied to a tenant.
- `POST /api/v1/auth/refresh` — exchanges a refresh token for a new access token.
- `GET /api/v1/auth/me` — current user + resolved permission list.

JWTs are stateless (no server-side revocation list in this MVP) — `POST /auth/logout` is a client-side instruction, not a real invalidation. Adding refresh-token revocation is the natural next step if that's needed.

RBAC: `roles` / `permissions` / `role_permissions` / `user_roles` tables. Three system roles are seeded idempotently (on tenant creation, and by `scripts/seed_data.py`): `tenant_admin`, `tenant_manager`, `tenant_viewer` — see `app/utils/permissions.py` for the exact permission sets.

## Object storage

Presigned **POST** is the primary upload path (`POST /uploads/presign`) — it lets us enforce a file-size cap and content-type via the S3 policy itself, and avoids CORS preflight issues some S3-compatible providers have with signed-header PUT. A presigned **PUT** path (`POST /uploads/presign-put`) exists for programmatic/API-key clients. After the frontend uploads directly to storage, `POST /uploads/confirm` verifies the object actually landed (`head_object`) before marking the asset active — GLB re-uploads bump the asset's `version` counter.

## Analytics

`POST /analytics/events` (and `/analytics/events/batch`) is public and idempotent — pass a client-generated `idempotency_key` and safe retries won't double-count. Admin reporting (`GET /admin/reports/overview|funnel|timeseries`) reads directly off the `analytics_events` table; no separate warehouse in this MVP.

## Running the test suite

Every model uses Postgres-only column types (native ENUM, JSONB, CITEXT, INET — see `app/db/base.py`), so the suite always runs against a real Postgres, but **never the dev database**. `tests/conftest.py` creates a dedicated `sparkleai_test` database (if missing) and runs `alembic upgrade head` against it automatically before anything else executes. Each test runs inside its own transaction that's rolled back afterward, so tests never leak state into each other.

**Locally** (Postgres reachable at `localhost:5432`, e.g. via `docker compose up -d postgres`):

```powershell
pip install -r requirements-dev.txt
pytest                              # full suite
pytest tests/test_auth.py           # one module
pytest tests/test_auth.py -k login  # one test / keyword match
pytest -v                           # verbose per-test output
```

Point at a different test database (e.g. CI, or a non-default port) with `TEST_DATABASE_URL`:

```powershell
$env:TEST_DATABASE_URL = "postgresql+asyncpg://sparkleai:sparkleai@localhost:5432/sparkleai_test"
pytest
```

**Inside Docker** (no local Python/Postgres install needed — uses the compose network):

```powershell
docker compose up -d postgres
docker compose run --rm backend pytest
```

Uploads are tested against a mocked S3 (`moto`) — no real MinIO/S3 needed for the test suite itself.

## Known MVP limitations (by design, not oversights)

- JWT refresh tokens are stateless — no revocation list yet.
- Analytics event FK ownership (session/product/asset belonging to the ingesting tenant) is enforced by the database FK constraint, not a pre-check query, to keep the hot ingestion path fast — a bad reference surfaces as a clean 422, not a 500.
- No rate limiting yet (flagged for post-MVP, e.g. slowapi + Redis).
- `analytics_events` isn't partitioned yet — see the comment on the model for the planned monthly-partition migration path once volume warrants it.

## Recommended post-MVP steps

Roughly in priority order once real traffic shows up:

1. Rate limiting on the public unauthenticated endpoints — see `docs/OPERATIONAL_NOTES.md` for which ones and a recommended approach.
2. Refresh-token revocation (a real logout, and a way to kill a compromised session without rotating `SECRET_KEY` for everyone).
3. `analytics_events` partitioning once volume approaches the range noted on the model.
4. CI is in place (`.github/workflows/ci.yml` — lint + test + Docker build); add a deploy job once there's a real target environment.

See `RELEASE_CHECKLIST.md` before any production deploy, and `docs/OPERATIONAL_NOTES.md` for day-2 operational tasks (inspecting analytics/audit data, rotating API keys and the JWT secret).
