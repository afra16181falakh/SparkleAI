from tests.factories import auth_headers

START_URL = "/api/v1/tryon/sessions"


async def test_start_and_end_session_flow(client, tenant_a):
    start_resp = await client.post(START_URL, json={}, headers={"X-Tenant-Slug": tenant_a.slug})
    assert start_resp.status_code == 200
    session = start_resp.json()
    assert session["status"] == "active"
    assert session["ended_at"] is None
    token = session["session_token"]

    end_resp = await client.patch(f"{START_URL}/{token}/end", headers={"X-Tenant-Slug": tenant_a.slug})
    assert end_resp.status_code == 200
    ended = end_resp.json()
    assert ended["status"] == "ended"
    assert ended["ended_at"] is not None
    assert ended["duration_seconds"] is not None


async def test_ending_a_session_twice_is_idempotent(client, tenant_a):
    start_resp = await client.post(START_URL, json={}, headers={"X-Tenant-Slug": tenant_a.slug})
    token = start_resp.json()["session_token"]

    first_end = await client.patch(f"{START_URL}/{token}/end", headers={"X-Tenant-Slug": tenant_a.slug})
    second_end = await client.patch(f"{START_URL}/{token}/end", headers={"X-Tenant-Slug": tenant_a.slug})

    assert first_end.status_code == 200
    assert second_end.status_code == 200
    assert first_end.json()["ended_at"] == second_end.json()["ended_at"]
    assert first_end.json()["duration_seconds"] == second_end.json()["duration_seconds"]


async def test_ending_unknown_session_is_404(client, tenant_a):
    resp = await client.patch(f"{START_URL}/does-not-exist/end", headers={"X-Tenant-Slug": tenant_a.slug})
    assert resp.status_code == 404


async def test_starting_session_with_unknown_product_is_404(client, tenant_a):
    resp = await client.post(
        START_URL,
        json={"product_id": "00000000-0000-0000-0000-000000000000"},
        headers={"X-Tenant-Slug": tenant_a.slug},
    )
    assert resp.status_code == 404


async def test_start_session_requires_resolvable_tenant(client):
    resp = await client.post(START_URL, json={})
    assert resp.status_code == 404


async def test_admin_can_list_sessions_scoped_to_own_tenant(client, tenant_a, tenant_b, admin_a):
    await client.post(START_URL, json={}, headers={"X-Tenant-Slug": tenant_a.slug})
    await client.post(START_URL, json={}, headers={"X-Tenant-Slug": tenant_b.slug})

    resp = await client.get(START_URL, headers=auth_headers(admin_a))
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 1


async def test_viewer_can_list_sessions(client, viewer_a):
    resp = await client.get(START_URL, headers=auth_headers(viewer_a))
    assert resp.status_code == 200
