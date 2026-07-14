async def test_health_liveness_ok(client):
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


async def test_readiness_ok_when_db_and_storage_reachable(client, mock_s3):
    resp = await client.get("/health/ready")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ready"
    assert body["database"] == "connected"
    assert body["storage"] == "connected"


async def test_readiness_degrades_gracefully_when_storage_unreachable(client, monkeypatch):
    """Storage being down must not flip readiness to unhealthy — only the
    `storage` field should reflect it. Force an actually-unreachable
    endpoint rather than assuming the ambient environment has no S3
    reachable — when this suite runs inside docker-compose, the real MinIO
    *is* reachable at the configured endpoint, which made this test
    environment-dependent and wrong there."""
    from app.core.config import settings
    from app.storage.s3_client import get_s3_client

    monkeypatch.setattr(settings, "S3_ENDPOINT_URL", "http://127.0.0.1:1")
    get_s3_client.cache_clear()
    try:
        resp = await client.get("/health/ready")
    finally:
        get_s3_client.cache_clear()

    assert resp.status_code == 200
    body = resp.json()
    assert body["database"] == "connected"
    assert body["storage"] == "unreachable"
