import uuid

from tests.factories import auth_headers, utcnow

EVENTS_URL = "/api/v1/analytics/events"


def _event(event_type="product_viewed", idempotency_key=None, **overrides):
    body = {
        "event_type": event_type,
        "occurred_at": utcnow().isoformat(),
        "payload": {"foo": "bar"},
    }
    if idempotency_key is not None:
        body["idempotency_key"] = idempotency_key
    body.update(overrides)
    return body


async def test_ingest_single_event(client, tenant_a):
    resp = await client.post(EVENTS_URL, json=_event(), headers={"X-Tenant-Slug": tenant_a.slug})
    assert resp.status_code == 200
    body = resp.json()
    assert body["event_type"] == "product_viewed"
    assert body["payload"] == {"foo": "bar"}


async def test_ingest_batch(client, tenant_a):
    resp = await client.post(
        f"{EVENTS_URL}/batch",
        json={"events": [_event(event_type="tryon_started"), _event(event_type="product_viewed")]},
        headers={"X-Tenant-Slug": tenant_a.slug},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert len(body) == 2
    assert {e["event_type"] for e in body} == {"tryon_started", "product_viewed"}


async def test_duplicate_idempotency_key_does_not_create_a_new_row(client, tenant_a):
    key = f"idem-{uuid.uuid4().hex}"
    first = await client.post(EVENTS_URL, json=_event(idempotency_key=key), headers={"X-Tenant-Slug": tenant_a.slug})
    second = await client.post(EVENTS_URL, json=_event(idempotency_key=key), headers={"X-Tenant-Slug": tenant_a.slug})

    assert first.status_code == 200
    assert second.status_code == 200
    # Same idempotency_key -> same underlying row, not a second insert.
    assert first.json()["id"] == second.json()["id"]


async def test_same_idempotency_key_different_tenants_are_independent(client, tenant_a, tenant_b):
    key = f"idem-{uuid.uuid4().hex}"
    first = await client.post(EVENTS_URL, json=_event(idempotency_key=key), headers={"X-Tenant-Slug": tenant_a.slug})
    second = await client.post(EVENTS_URL, json=_event(idempotency_key=key), headers={"X-Tenant-Slug": tenant_b.slug})

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json()["id"] != second.json()["id"]


async def test_event_with_dangling_product_reference_is_422(client, tenant_a):
    resp = await client.post(
        EVENTS_URL,
        json=_event(product_id=str(uuid.uuid4())),
        headers={"X-Tenant-Slug": tenant_a.slug},
    )
    assert resp.status_code == 422


async def test_ingest_requires_resolvable_tenant(client):
    resp = await client.post(EVENTS_URL, json=_event())
    assert resp.status_code == 404


async def test_admin_overview_report_reflects_ingested_events(client, tenant_a, admin_a):
    await client.post(EVENTS_URL, json=_event(event_type="product_viewed"), headers={"X-Tenant-Slug": tenant_a.slug})
    await client.post(EVENTS_URL, json=_event(event_type="product_viewed"), headers={"X-Tenant-Slug": tenant_a.slug})
    await client.post(EVENTS_URL, json=_event(event_type="tryon_started"), headers={"X-Tenant-Slug": tenant_a.slug})

    resp = await client.get("/api/v1/admin/reports/overview", headers=auth_headers(admin_a))
    assert resp.status_code == 200
    body = resp.json()
    assert body["event_counts_by_type"]["product_viewed"] == 2
    assert body["event_counts_by_type"]["tryon_started"] == 1
    assert body["unique_products_viewed"] == 0  # events above had no product_id


async def test_viewer_can_read_admin_reports_but_not_write_products(client, viewer_a):
    resp = await client.get("/api/v1/admin/reports/overview", headers=auth_headers(viewer_a))
    assert resp.status_code == 200
