import json
import pytest
from pathlib import Path
from fastapi.testclient import TestClient

from app.main import app
from app.schemas.product import ProductCategory
from app.services.asset_service import AssetService, get_asset_service


@pytest.fixture
def test_client():
    with TestClient(app) as client:
        yield client


@pytest.fixture
def asset_service():
    service = get_asset_service()
    service.scan_assets()
    return service


def test_asset_service_scan(asset_service):
    """Test that AssetService scans the backend/assets directory and loads products."""
    products = asset_service.list_products()
    assert len(products) > 0

    categories = asset_service.list_categories()
    assert len(categories) > 0
    assert ProductCategory.RING in categories
    assert ProductCategory.NECKLACE in categories
    assert ProductCategory.BRACELET in categories
    assert ProductCategory.EARRING in categories


def test_asset_service_filter_by_category(asset_service):
    """Test filtering products by category."""
    rings = asset_service.list_products(category=ProductCategory.RING)
    assert len(rings) > 0
    for ring in rings:
        assert ring.category == ProductCategory.RING

    necklaces = asset_service.list_products(category=ProductCategory.NECKLACE)
    assert len(necklaces) > 0
    for necklace in necklaces:
        assert necklace.category == ProductCategory.NECKLACE


def test_asset_service_get_by_id(asset_service):
    """Test retrieving product by ID."""
    product = asset_service.get_product_by_id("ring1")
    assert product is not None
    assert product.id == "ring1"
    assert product.category == ProductCategory.RING
    assert product.image_url.startswith("/assets/")
    assert product.metadata.raw_metadata["id"] == "ring1"

    non_existent = asset_service.get_product_by_id("non_existent_product_123")
    assert non_existent is None


def test_asset_service_reload(asset_service):
    """Test reloading the asset catalog cache."""
    initial_products = asset_service.list_products()
    reloaded_products = asset_service.reload()
    assert len(initial_products) == len(reloaded_products)


def test_asset_service_validation_errors_and_warnings(tmp_path, caplog):
    """Test that missing required files trigger errors and missing optional files trigger warnings."""
    # Create mock assets structure in tmp_path
    rings_dir = tmp_path / "rings"
    rings_dir.mkdir(parents=True)

    # Product 1: Missing required image -> Error logged, product skipped
    bad_product_json = rings_dir / "bad_processed.json"
    bad_product_json.write_text(json.dumps({
        "id": "bad1",
        "name": "Bad Ring",
        "category": "ring",
        "image": "missing_image.png"
    }))

    # Product 2: Valid required image, missing optional preview -> Warning logged, product valid
    good_img = rings_dir / "good_processed.png"
    good_img.write_text("fake_png_data")
    good_product_json = rings_dir / "good_processed.json"
    good_product_json.write_text(json.dumps({
        "id": "good1",
        "name": "Good Ring",
        "category": "ring",
        "image": "good_processed.png",
        "preview": "missing_preview.png"
    }))

    service = AssetService(assets_dir=tmp_path)
    with caplog.at_level("WARNING"):
        loaded = service.scan_assets()

    # Verify only valid product is loaded
    loaded_ids = [p.id for p in loaded]
    assert "good1" in loaded_ids
    assert "bad1" not in loaded_ids

    # Check warning was logged for missing preview
    assert any("optional preview file" in record.message for record in caplog.records)
    # Check error was logged for missing image
    assert any("required image file" in record.message for record in caplog.records)


def test_api_list_categories(test_client):
    """Test GET /api/v1/categories endpoint."""
    response = test_client.get("/api/v1/categories")
    assert response.status_code == 200
    data = response.json()
    assert "total" in data
    assert "categories" in data
    assert data["total"] > 0
    assert "ring" in data["categories"]


def test_api_list_products(test_client):
    """Test GET /api/v1/products endpoint."""
    response = test_client.get("/api/v1/products")
    assert response.status_code == 200
    data = response.json()
    assert "total" in data
    assert "products" in data
    assert data["total"] > 0

    # Test filtering by category (both singular and plural)
    ring_resp = test_client.get("/api/v1/products?category=ring")
    assert ring_resp.status_code == 200
    rings_data = ring_resp.json()
    assert len(rings_data["products"]) > 0
    assert all(p["category"] == "ring" for p in rings_data["products"])

    plural_ring_resp = test_client.get("/api/v1/products?category=rings")
    assert plural_ring_resp.status_code == 200
    assert len(plural_ring_resp.json()["products"]) == len(rings_data["products"])


def test_api_get_product_by_id(test_client):
    """Test GET /api/v1/products/{product_id} endpoint."""
    response = test_client.get("/api/v1/products/ring1")
    assert response.status_code == 200
    product = response.json()
    assert product["id"] == "ring1"
    assert product["category"] == "ring"
    assert product["image_url"].startswith("/assets/")

    # Non-existent product
    notFoundResp = test_client.get("/api/v1/products/non_existent_999")
    assert notFoundResp.status_code == 404
    assert "not found" in notFoundResp.json()["detail"].lower()


def test_static_assets_serving(test_client):
    """Test static image serving via /assets endpoint."""
    response = test_client.get("/assets/rings/ring1_processed.png")
    assert response.status_code == 200
    assert response.headers["content-type"] in ["image/png", "application/octet-stream"]
