"""Shared test fixtures.

Test database strategy: every model in this project uses Postgres-only
column types (native ENUM via app.db.base.pg_enum, JSONB, CITEXT, INET) —
see app/db/base.py and app/db/mixins.py. SQLite cannot represent this
schema, so these tests always run against a real Postgres, but never the
dev database: a dedicated `..._test` database is created (if missing) and
migrated with the project's own Alembic chain before anything else runs.

The DATABASE_URL environment variable is forced to point at that test
database *before* anything under app/ is imported, so the app's own
module-level engine (app/db/session.py) — the same one /health/ready reads
directly — is bound to the test database from the start. Each test then
runs inside a connection + SAVEPOINT that is rolled back afterward, so
tests never leak state into one another and never need to re-run
migrations per test.
"""

import asyncio
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.pool import NullPool

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _resolve_test_database_url() -> str:
    explicit = os.environ.get("TEST_DATABASE_URL")
    if explicit:
        return explicit

    base = os.environ.get("DATABASE_URL", "postgresql+asyncpg://sparkleai:sparkleai@localhost:5432/sparkleai")
    root, _, db_name = base.rpartition("/")
    if db_name == "sparkleai_test":
        return base
    return f"{root}/sparkleai_test"


TEST_DATABASE_URL = _resolve_test_database_url()
# Force this before any `app.*` import happens (including via this very
# module's own later imports) so the app's module-level engine and
# pydantic-settings both resolve to the test database, never the dev one.
os.environ["DATABASE_URL"] = TEST_DATABASE_URL

_DB_NAME_RE = re.compile(r"^[A-Za-z0-9_]+$")


async def _ensure_database_exists(test_db_url: str) -> None:
    url = make_url(test_db_url)
    db_name = url.database
    if not db_name or not _DB_NAME_RE.match(db_name):
        raise RuntimeError(f"Refusing to auto-create database with unexpected name: {db_name!r}")

    admin_url = url.set(database="postgres")
    admin_engine = create_async_engine(admin_url, isolation_level="AUTOCOMMIT", poolclass=NullPool)
    try:
        async with admin_engine.connect() as conn:
            exists = await conn.scalar(text("SELECT 1 FROM pg_database WHERE datname = :name"), {"name": db_name})
            if not exists:
                # Identifier can't be bound as a parameter; validated above.
                await conn.execute(text(f'CREATE DATABASE "{db_name}"'))
    finally:
        await admin_engine.dispose()


def _run_migrations(test_db_url: str) -> None:
    env = os.environ.copy()
    env["DATABASE_URL"] = test_db_url
    result = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=str(PROJECT_ROOT),
        env=env,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(
            "alembic upgrade head failed against the test database:\n"
            f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
        )


@pytest.fixture(scope="session", autouse=True)
def _test_database_ready():
    """One-time, synchronous DB prep: create the test database if missing
    and run migrations against it. Uses its own throwaway asyncio.run() loop
    rather than a pytest-asyncio-managed one, specifically so it can never
    become the loop that a later asyncpg connection ends up bound to (see
    db_session below for why that matters)."""
    asyncio.run(_ensure_database_exists(TEST_DATABASE_URL))
    _run_migrations(TEST_DATABASE_URL)


@pytest_asyncio.fixture(autouse=True)
async def _reset_app_engine():
    """app.db.session.engine is a module-level singleton that /health/ready
    reads directly. asyncpg connections are bound to the event loop they
    were created on, and pytest-asyncio gives each test function its own
    loop by default — so a pool that lazily established a connection during
    one test's loop would break the next test that touches it. Disposing
    before (and after) every test guarantees the pool is always empty at the
    start of a test, so its first use lazily reconnects on that test's own,
    current loop."""
    from app.db.session import engine as app_engine

    await app_engine.dispose()
    yield
    await app_engine.dispose()


@pytest_asyncio.fixture
async def db_session(_test_database_ready):
    """A brand-new engine + connection + SAVEPOINT per test, created and
    disposed entirely within the single test function that requests it —
    never shared across tests, so it can never be reused from a different
    event loop than the one it was created on."""
    test_engine = create_async_engine(TEST_DATABASE_URL, poolclass=NullPool)
    try:
        async with test_engine.connect() as conn:
            await conn.begin()
            session = AsyncSession(bind=conn, join_transaction_mode="create_savepoint", expire_on_commit=False)
            try:
                yield session
            finally:
                await session.close()
                await conn.rollback()
    finally:
        await test_engine.dispose()


@pytest_asyncio.fixture
async def client(db_session):
    """httpx AsyncClient wired directly into the ASGI app, with the DB
    session dependency overridden to the per-test transactional session
    above — every request in a test shares the same DB transaction as the
    test's own setup code."""
    from app.dependencies.db import get_db_session
    from app.main import app

    async def _override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = _override_get_db_session
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def tenant_a(db_session):
    from tests.factories import create_tenant

    return await create_tenant(db_session, slug="tenant-a")


@pytest_asyncio.fixture
async def tenant_b(db_session):
    from tests.factories import create_tenant

    return await create_tenant(db_session, slug="tenant-b")


@pytest_asyncio.fixture
async def admin_a(db_session, tenant_a):
    from tests.factories import create_user

    return await create_user(
        db_session, tenant_a.id, email="admin@tenant-a.example.com", role_names=["tenant_admin"]
    )


@pytest_asyncio.fixture
async def manager_a(db_session, tenant_a):
    from tests.factories import create_user

    return await create_user(
        db_session, tenant_a.id, email="manager@tenant-a.example.com", role_names=["tenant_manager"]
    )


@pytest_asyncio.fixture
async def viewer_a(db_session, tenant_a):
    from tests.factories import create_user

    return await create_user(
        db_session, tenant_a.id, email="viewer@tenant-a.example.com", role_names=["tenant_viewer"]
    )


@pytest_asyncio.fixture
async def admin_b(db_session, tenant_b):
    from tests.factories import create_user

    return await create_user(
        db_session, tenant_b.id, email="admin@tenant-b.example.com", role_names=["tenant_admin"]
    )


@pytest_asyncio.fixture
async def superuser(db_session):
    from tests.factories import create_superuser

    return await create_superuser(db_session, email="root@platform.example.com")


@pytest.fixture
def mock_s3():
    """Mocked S3 (moto) for the upload flow — no real MinIO/S3 needed.
    get_s3_client() is lru_cache'd, so it must be cleared both before and
    after the mock is active or a real client instance could leak across
    tests."""
    from botocore.exceptions import ClientError
    from moto import mock_aws

    from app.core.config import settings
    from app.storage.s3_client import get_s3_client

    get_s3_client.cache_clear()
    with mock_aws():
        client = get_s3_client()
        try:
            client.create_bucket(Bucket=settings.S3_BUCKET_NAME)
        except ClientError as exc:
            # moto's backend registry isn't always reset between separate
            # mock_aws() contexts within one process; the bucket persisting
            # is harmless for what these tests need.
            if exc.response.get("Error", {}).get("Code") not in ("BucketAlreadyOwnedByYou", "BucketAlreadyExists"):
                raise
        yield client
    get_s3_client.cache_clear()
