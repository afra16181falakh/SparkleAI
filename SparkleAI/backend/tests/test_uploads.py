from app.core.config import settings
from tests.factories import auth_headers


async def _create_product_and_asset(client, admin_a) -> tuple[str, str]:
    product_resp = await client.post(
        "/api/v1/products",
        json={"sku": "UPLOAD-1", "name": "Upload Test", "category": "ring", "price": "10.00"},
        headers=auth_headers(admin_a),
    )
    product_id = product_resp.json()["id"]

    asset_resp = await client.post(
        "/api/v1/assets",
        json={"product_id": product_id, "category": "ring"},
        headers=auth_headers(admin_a),
    )
    return product_id, asset_resp.json()["id"]


async def test_presign_post_and_put_both_work(client, admin_a, mock_s3):
    _, asset_id = await _create_product_and_asset(client, admin_a)

    presign_post = await client.post(
        "/api/v1/uploads/presign",
        json={"asset_id": asset_id, "file_kind": "glb", "content_type": "model/gltf-binary"},
        headers=auth_headers(admin_a),
    )
    assert presign_post.status_code == 200
    post_body = presign_post.json()
    assert post_body["url"]
    assert post_body["fields"]
    assert post_body["storage_key"].startswith(f"tenants/{admin_a.tenant_id}/assets/{asset_id}/")

    presign_put = await client.post(
        "/api/v1/uploads/presign-put",
        json={"asset_id": asset_id, "file_kind": "thumbnail", "content_type": "image/jpeg"},
        headers=auth_headers(admin_a),
    )
    assert presign_put.status_code == 200
    assert presign_put.json()["storage_key"].startswith(f"tenants/{admin_a.tenant_id}/assets/{asset_id}/")


async def test_confirm_upload_activates_asset(client, admin_a, mock_s3):
    _, asset_id = await _create_product_and_asset(client, admin_a)

    presign_resp = await client.post(
        "/api/v1/uploads/presign",
        json={"asset_id": asset_id, "file_kind": "glb", "content_type": "model/gltf-binary"},
        headers=auth_headers(admin_a),
    )
    storage_key = presign_resp.json()["storage_key"]

    # Simulate the frontend's direct-to-S3 upload completing.
    mock_s3.put_object(Bucket=settings.S3_BUCKET_NAME, Key=storage_key, Body=b"fake-glb-bytes")

    confirm_resp = await client.post(
        "/api/v1/uploads/confirm",
        json={"asset_id": asset_id, "file_kind": "glb", "storage_key": storage_key},
        headers=auth_headers(admin_a),
    )
    assert confirm_resp.status_code == 200
    assert confirm_resp.json()["asset_id"] == asset_id

    asset_resp = await client.get(f"/api/v1/assets/{asset_id}", headers=auth_headers(admin_a))
    asset = asset_resp.json()
    assert asset["status"] == "active"
    assert asset["version"] == 1


async def test_reconfirming_a_new_glb_bumps_version(client, admin_a, mock_s3):
    _, asset_id = await _create_product_and_asset(client, admin_a)

    async def _upload_and_confirm():
        presign_resp = await client.post(
            "/api/v1/uploads/presign",
            json={"asset_id": asset_id, "file_kind": "glb", "content_type": "model/gltf-binary"},
            headers=auth_headers(admin_a),
        )
        storage_key = presign_resp.json()["storage_key"]
        mock_s3.put_object(Bucket=settings.S3_BUCKET_NAME, Key=storage_key, Body=b"bytes")
        return await client.post(
            "/api/v1/uploads/confirm",
            json={"asset_id": asset_id, "file_kind": "glb", "storage_key": storage_key},
            headers=auth_headers(admin_a),
        )

    first = await _upload_and_confirm()
    assert first.status_code == 200
    second = await _upload_and_confirm()
    assert second.status_code == 200

    asset_resp = await client.get(f"/api/v1/assets/{asset_id}", headers=auth_headers(admin_a))
    assert asset_resp.json()["version"] == 2


async def test_confirm_rejects_storage_key_outside_asset_scope(client, admin_a, mock_s3):
    _, asset_id = await _create_product_and_asset(client, admin_a)

    resp = await client.post(
        "/api/v1/uploads/confirm",
        json={"asset_id": asset_id, "file_kind": "glb", "storage_key": "tenants/someone-else/assets/x/y.glb"},
        headers=auth_headers(admin_a),
    )
    assert resp.status_code == 422


async def test_confirm_rejects_object_that_was_never_uploaded(client, admin_a, mock_s3):
    _, asset_id = await _create_product_and_asset(client, admin_a)
    fake_key = f"tenants/{admin_a.tenant_id}/assets/{asset_id}/never-uploaded.glb"

    resp = await client.post(
        "/api/v1/uploads/confirm",
        json={"asset_id": asset_id, "file_kind": "glb", "storage_key": fake_key},
        headers=auth_headers(admin_a),
    )
    assert resp.status_code == 422


async def test_invalid_file_kind_is_rejected_with_422(client, admin_a):
    _, asset_id = await _create_product_and_asset(client, admin_a)

    resp = await client.post(
        "/api/v1/uploads/presign",
        json={"asset_id": asset_id, "file_kind": "exe", "content_type": "application/octet-stream"},
        headers=auth_headers(admin_a),
    )
    assert resp.status_code == 422


async def test_presign_for_nonexistent_asset_is_404(client, admin_a):
    resp = await client.post(
        "/api/v1/uploads/presign",
        json={
            "asset_id": "00000000-0000-0000-0000-000000000000",
            "file_kind": "glb",
            "content_type": "model/gltf-binary",
        },
        headers=auth_headers(admin_a),
    )
    assert resp.status_code == 404


async def test_viewer_cannot_presign_uploads(client, viewer_a):
    resp = await client.post(
        "/api/v1/uploads/presign",
        json={
            "asset_id": "00000000-0000-0000-0000-000000000000",
            "file_kind": "glb",
            "content_type": "model/gltf-binary",
        },
        headers=auth_headers(viewer_a),
    )
    assert resp.status_code == 403
