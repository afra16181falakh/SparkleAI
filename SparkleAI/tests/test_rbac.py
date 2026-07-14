from tests.factories import auth_headers

PRODUCT_PAYLOAD = {"sku": "RBAC-1", "name": "RBAC Test Ring", "category": "ring", "price": "10.00"}


async def test_no_credentials_returns_401_not_403(client):
    resp = await client.get("/api/v1/products")
    assert resp.status_code == 401


async def test_viewer_cannot_create_product(client, viewer_a):
    resp = await client.post("/api/v1/products", json=PRODUCT_PAYLOAD, headers=auth_headers(viewer_a))
    assert resp.status_code == 403


async def test_viewer_can_list_products(client, viewer_a):
    resp = await client.get("/api/v1/products", headers=auth_headers(viewer_a))
    assert resp.status_code == 200


async def test_admin_can_create_product(client, admin_a):
    resp = await client.post("/api/v1/products", json=PRODUCT_PAYLOAD, headers=auth_headers(admin_a))
    assert resp.status_code == 200


async def test_manager_can_create_and_update_product(client, manager_a):
    create_resp = await client.post("/api/v1/products", json=PRODUCT_PAYLOAD, headers=auth_headers(manager_a))
    assert create_resp.status_code == 200
    product_id = create_resp.json()["id"]

    update_resp = await client.patch(
        f"/api/v1/products/{product_id}", json={"name": "Renamed"}, headers=auth_headers(manager_a)
    )
    assert update_resp.status_code == 200
    assert update_resp.json()["name"] == "Renamed"


async def test_viewer_cannot_manage_roles(client, viewer_a):
    resp = await client.put(
        f"/api/v1/users/{viewer_a.id}/roles",
        json={"role_names": ["tenant_viewer"]},
        headers=auth_headers(viewer_a),
    )
    assert resp.status_code == 403


async def test_manager_cannot_manage_roles(client, manager_a):
    resp = await client.put(
        f"/api/v1/users/{manager_a.id}/roles",
        json={"role_names": ["tenant_manager"]},
        headers=auth_headers(manager_a),
    )
    assert resp.status_code == 403


async def test_manager_cannot_list_users(client, manager_a):
    """tenant_manager has no user:read in the system role catalog."""
    resp = await client.get("/api/v1/users", headers=auth_headers(manager_a))
    assert resp.status_code == 403


async def test_admin_can_manage_roles(client, admin_a, viewer_a):
    resp = await client.put(
        f"/api/v1/users/{viewer_a.id}/roles",
        json={"role_names": ["tenant_manager"]},
        headers=auth_headers(admin_a),
    )
    assert resp.status_code == 204


async def test_superuser_without_tenant_is_rejected_from_tenant_scoped_route(client, superuser):
    resp = await client.post("/api/v1/products", json=PRODUCT_PAYLOAD, headers=auth_headers(superuser))
    assert resp.status_code == 403


async def test_non_superuser_cannot_create_tenants(client, admin_a):
    resp = await client.post(
        "/api/v1/tenants", json={"name": "New Co", "slug": "new-co"}, headers=auth_headers(admin_a)
    )
    assert resp.status_code == 403


async def test_superuser_can_create_tenants(client, superuser):
    resp = await client.post(
        "/api/v1/tenants", json={"name": "New Co", "slug": "new-co"}, headers=auth_headers(superuser)
    )
    assert resp.status_code == 200
    assert resp.json()["slug"] == "new-co"
