from tests.factories import auth_headers, create_product

PRODUCT_PAYLOAD = {
    "sku": "PROD-1",
    "name": "Diamond Ring",
    "category": "ring",
    "price": "199.99",
}


async def test_create_list_get_update_lifecycle(client, admin_a):
    create_resp = await client.post("/api/v1/products", json=PRODUCT_PAYLOAD, headers=auth_headers(admin_a))
    assert create_resp.status_code == 200
    created = create_resp.json()
    product_id = created["id"]
    assert created["sku"] == "PROD-1"
    assert created["status"] == "draft"  # schema default when not specified

    list_resp = await client.get("/api/v1/products", headers=auth_headers(admin_a))
    assert list_resp.status_code == 200
    assert any(p["id"] == product_id for p in list_resp.json()["items"])

    get_resp = await client.get(f"/api/v1/products/{product_id}", headers=auth_headers(admin_a))
    assert get_resp.status_code == 200
    assert get_resp.json()["name"] == "Diamond Ring"

    update_resp = await client.patch(
        f"/api/v1/products/{product_id}",
        json={"name": "Diamond Ring (Updated)", "price": "249.99"},
        headers=auth_headers(admin_a),
    )
    assert update_resp.status_code == 200
    assert update_resp.json()["name"] == "Diamond Ring (Updated)"
    assert update_resp.json()["price"] == "249.99"


async def test_duplicate_sku_within_tenant_is_conflict(client, admin_a):
    first = await client.post("/api/v1/products", json=PRODUCT_PAYLOAD, headers=auth_headers(admin_a))
    assert first.status_code == 200

    second = await client.post("/api/v1/products", json=PRODUCT_PAYLOAD, headers=auth_headers(admin_a))
    assert second.status_code == 409


async def test_same_sku_allowed_across_different_tenants(client, admin_a, admin_b):
    first = await client.post("/api/v1/products", json=PRODUCT_PAYLOAD, headers=auth_headers(admin_a))
    second = await client.post("/api/v1/products", json=PRODUCT_PAYLOAD, headers=auth_headers(admin_b))
    assert first.status_code == 200
    assert second.status_code == 200


async def test_soft_deleted_product_is_no_longer_visible(client, admin_a):
    create_resp = await client.post("/api/v1/products", json=PRODUCT_PAYLOAD, headers=auth_headers(admin_a))
    product_id = create_resp.json()["id"]

    delete_resp = await client.delete(f"/api/v1/products/{product_id}", headers=auth_headers(admin_a))
    assert delete_resp.status_code == 204

    get_resp = await client.get(f"/api/v1/products/{product_id}", headers=auth_headers(admin_a))
    assert get_resp.status_code == 404

    list_resp = await client.get("/api/v1/products", headers=auth_headers(admin_a))
    assert all(p["id"] != product_id for p in list_resp.json()["items"])


async def test_get_nonexistent_product_is_404(client, admin_a):
    resp = await client.get(
        "/api/v1/products/00000000-0000-0000-0000-000000000000", headers=auth_headers(admin_a)
    )
    assert resp.status_code == 404


async def test_list_filters_by_category(client, admin_a, tenant_a, db_session):
    from app.utils.enums import ProductCategory

    await create_product(db_session, tenant_a.id, sku="RING-1", category=ProductCategory.RING)
    await create_product(db_session, tenant_a.id, sku="NECK-1", category=ProductCategory.NECKLACE)

    resp = await client.get("/api/v1/products?category=ring", headers=auth_headers(admin_a))
    assert resp.status_code == 200
    skus = {p["sku"] for p in resp.json()["items"]}
    assert "RING-1" in skus
    assert "NECK-1" not in skus
