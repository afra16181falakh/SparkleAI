from app.utils.enums import ProductStatus
from tests.factories import auth_headers, create_product


async def test_product_not_visible_across_tenants(client, tenant_a, tenant_b, admin_a, db_session):
    product_b = await create_product(db_session, tenant_b.id, sku="ONLY-B-1")

    # admin_a is authenticated for tenant A only; tenant B's product must be
    # invisible, not just "forbidden" — a 404 tells an attacker nothing about
    # whether the id even exists in another tenant.
    resp = await client.get(f"/api/v1/products/{product_b.id}", headers=auth_headers(admin_a))
    assert resp.status_code == 404


async def test_product_list_only_returns_own_tenant(client, tenant_a, tenant_b, admin_a, db_session):
    await create_product(db_session, tenant_a.id, sku="A-ITEM-1")
    await create_product(db_session, tenant_b.id, sku="B-ITEM-1")

    resp = await client.get("/api/v1/products", headers=auth_headers(admin_a))
    assert resp.status_code == 200
    skus = {item["sku"] for item in resp.json()["items"]}
    assert "A-ITEM-1" in skus
    assert "B-ITEM-1" not in skus


async def test_jwt_tenant_binding_ignores_client_supplied_header(client, tenant_a, tenant_b, admin_a, db_session):
    """admin_a's JWT is bound to tenant A. Passing an X-Tenant-Slug header for
    tenant B must not move which tenant's data the request sees — tenant
    scoping for JWT auth comes only from the signed claim, never a header."""
    await create_product(db_session, tenant_a.id, sku="A-ONLY")
    await create_product(db_session, tenant_b.id, sku="B-ONLY")

    resp = await client.get(
        "/api/v1/products",
        headers={**auth_headers(admin_a), "X-Tenant-Slug": tenant_b.slug},
    )
    assert resp.status_code == 200
    skus = {item["sku"] for item in resp.json()["items"]}
    assert skus == {"A-ONLY"}


async def test_storefront_only_exposes_active_products_for_resolved_tenant(client, tenant_a, tenant_b, db_session):
    await create_product(db_session, tenant_a.id, sku="A-ACTIVE", status=ProductStatus.ACTIVE)
    await create_product(db_session, tenant_a.id, sku="A-DRAFT", status=ProductStatus.DRAFT)
    await create_product(db_session, tenant_b.id, sku="B-ACTIVE", status=ProductStatus.ACTIVE)

    resp = await client.get("/api/v1/storefront/products", headers={"X-Tenant-Slug": tenant_a.slug})
    assert resp.status_code == 200
    skus = {item["sku"] for item in resp.json()["items"]}
    assert skus == {"A-ACTIVE"}


async def test_storefront_requires_a_resolvable_tenant(client):
    resp = await client.get("/api/v1/storefront/products")
    assert resp.status_code == 404
