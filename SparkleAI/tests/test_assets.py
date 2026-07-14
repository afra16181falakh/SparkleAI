from tests.factories import auth_headers, create_product


async def _create_product(client, admin_a, sku="ASSET-PROD-1"):
    resp = await client.post(
        "/api/v1/products",
        json={"sku": sku, "name": "Asset Product", "category": "necklace", "price": "50.00"},
        headers=auth_headers(admin_a),
    )
    assert resp.status_code == 200
    return resp.json()["id"]


async def test_create_and_list_assets_for_product(client, admin_a, tenant_a):
    product_id = await _create_product(client, admin_a)

    create_resp = await client.post(
        "/api/v1/assets",
        json={"product_id": product_id, "category": "necklace", "material_tags": ["gold"]},
        headers=auth_headers(admin_a),
    )
    assert create_resp.status_code == 200
    asset = create_resp.json()
    assert asset["status"] == "inactive"  # not ACTIVE until a GLB is uploaded+confirmed
    assert asset["material_tags"] == ["gold"]

    list_resp = await client.get("/api/v1/assets", headers=auth_headers(admin_a))
    assert list_resp.status_code == 200
    assert any(a["id"] == asset["id"] for a in list_resp.json()["items"])

    # Storefront only ever returns ACTIVE assets, and this one hasn't gone
    # through the upload+confirm flow yet, so it must not appear here.
    storefront_assets_resp = await client.get(
        f"/api/v1/storefront/products/{product_id}/assets", headers={"X-Tenant-Slug": tenant_a.slug}
    )
    assert storefront_assets_resp.status_code == 200
    assert storefront_assets_resp.json()["items"] == []


async def test_asset_for_nonexistent_product_is_404(client, admin_a):
    resp = await client.post(
        "/api/v1/assets",
        json={"product_id": "00000000-0000-0000-0000-000000000000", "category": "ring"},
        headers=auth_headers(admin_a),
    )
    assert resp.status_code == 404


async def test_update_asset_metadata(client, admin_a):
    product_id = await _create_product(client, admin_a)
    create_resp = await client.post(
        "/api/v1/assets",
        json={"product_id": product_id, "category": "necklace"},
        headers=auth_headers(admin_a),
    )
    asset_id = create_resp.json()["id"]

    update_resp = await client.patch(
        f"/api/v1/assets/{asset_id}",
        json={"material_tags": ["rose_gold", "diamond"]},
        headers=auth_headers(admin_a),
    )
    assert update_resp.status_code == 200
    assert update_resp.json()["material_tags"] == ["rose_gold", "diamond"]


async def test_asset_not_visible_across_tenants(client, admin_a, tenant_b, db_session):
    from app.models.jewellery_asset import JewelleryAsset
    from app.utils.enums import ProductCategory

    product_b = await create_product(db_session, tenant_b.id, sku="B-PRODUCT")
    asset_b = JewelleryAsset(
        tenant_id=tenant_b.id,
        product_id=product_b.id,
        category=ProductCategory.RING,
        glb_url="",
        glb_storage_key="",
    )
    db_session.add(asset_b)
    await db_session.flush()

    resp = await client.get(f"/api/v1/assets/{asset_b.id}", headers=auth_headers(admin_a))
    assert resp.status_code == 404
