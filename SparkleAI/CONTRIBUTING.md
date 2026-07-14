# Contributing

## Prerequisites

- Python 3.11 (the project pins against 3.11; other versions are untested)
- Docker Desktop (recommended path — Postgres 16 + MinIO + the API, no host installs needed)
- Git

## Setting up a local venv

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt          # runtime deps only
pip install -r requirements-dev.txt       # adds pytest, httpx, moto, ruff (installs requirements.txt too)
```

Verify the app actually imports before doing anything else — this catches dependency/version mismatches immediately:

```powershell
python -c "from app.main import app; print(len(app.routes), 'routes loaded')"
```

If this fails with an `AttributeError` pointing at `starlette.status` or similar, your installed package versions have drifted from `requirements.txt`'s pins — reinstall into a clean venv rather than patching around it.

## Linting

```powershell
ruff check app scripts alembic
ruff check app scripts alembic --fix   # auto-fixes what it safely can
```

One known false positive: `ruff` flags `app/models/tenant.py`'s `Mapped["BrandProfile"]` forward reference as `F821 Undefined name`. This is not a bug — SQLAlchemy resolves that string annotation lazily via its mapper registry once `app/models/__init__.py` has imported every model, which happens before any mapper is configured. Confirmed by running `sqlalchemy.orm.configure_mappers()` after importing `app.models` — it succeeds.

## Running the stack (Docker — recommended)

```powershell
Copy-Item .env.example .env
docker compose up -d --build
docker compose exec backend python -m scripts.seed_data
```

See the README's Quick Start section for the full manual verification walkthrough (login → product → upload → try-on session → analytics → admin report).

## Running tests

```powershell
docker compose up -d postgres   # tests need a real Postgres — see tests/conftest.py docstring for why
pytest                           # full suite
pytest tests/test_auth.py -v     # one module, verbose
```

`tests/conftest.py` auto-creates a dedicated `sparkleai_test` database and runs migrations against it — it never touches your dev database. Uploads are tested against a mocked S3 (`moto`), not real MinIO. See the README's "Running the test suite" section for the full set of invocations, including running inside Docker.

Note: `aiosqlite` is in `requirements-dev.txt` but unused by the current suite — every model relies on Postgres-only column types (native ENUM, JSONB, CITEXT, INET), so SQLite can't represent this schema. It's left in place in case a future narrowly-scoped unit test wants a lightweight non-Postgres fixture for logic that doesn't touch those types.

## Before committing

- Run `ruff check app scripts alembic` and fix anything it flags (aside from the known `tenant.py` false positive above).
- If you touched models, generate a migration: `alembic revision --autogenerate -m "describe the change"`, then read the generated file before committing it — autogenerate does not always get enum/constraint changes right.
- Don't commit `.env` (it's gitignored) — only `.env.example` should ever be tracked.
