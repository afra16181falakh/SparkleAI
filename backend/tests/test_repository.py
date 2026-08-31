import pytest
from pathlib import Path
from fastapi.testclient import TestClient

from app.api.dependencies import get_tryon_service_dep
from app.core.settings import get_settings
from app.main import app
from app.services.asset_service import get_asset_service
from app.services.tryon_repository_service import TryOnRepositoryService, get_tryon_repository_service
from app.services.tryon_service import ProductNotFoundError, TryOnService, TryOnServiceError


@pytest.fixture
def repo_service():
    service = get_tryon_repository_service()
    service.load_repository()
    return service


@pytest.fixture
def tryon_service_repo(repo_service):
    asset_svc = get_asset_service()
    asset_svc.scan_assets()
    return TryOnService(
        asset_service=asset_svc,
        repository_service=repo_service,
    )


@pytest.fixture
def test_client(tryon_service_repo):
    app.dependency_overrides[get_tryon_service_dep] = lambda: tryon_service_repo
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


def test_repository_service_load(repo_service):
    """Test that TryOnRepositoryService loads manifest.json and indexes images."""
    total_images = repo_service.load_repository()
    assert total_images > 0

    # Test valid combination lookup
    result = repo_service.get_tryon_image(model_id="face1", product_id="necklace1")
    assert result is not None
    image_bytes, mime = result
    assert isinstance(image_bytes, bytes)
    assert len(image_bytes) > 0
    assert mime in ["image/png", "image/jpeg", "image/webp"]

    # Test non-existent combination returns None
    missing = repo_service.get_tryon_image(model_id="face1", product_id="invalid_necklace_xyz")
    assert missing is None


def test_tryon_service_repository_mode_success(tryon_service_repo):
    """Test TryOnService serving image directly from repository in repository mode."""
    # Ensure TRYON_MODE is repository
    settings = get_settings()
    settings.TRYON_MODE = "repository"

    image_bytes, mime = tryon_service_repo.perform_tryon(
        product_id="necklace1",
        model_id="face1",
    )
    assert isinstance(image_bytes, bytes)
    assert len(image_bytes) > 0
    assert mime in ["image/png", "image/jpeg"]


def test_tryon_service_repository_mode_not_found(tryon_service_repo):
    """Test TryOnService raises ProductNotFoundError (404) for missing combination."""
    settings = get_settings()
    settings.TRYON_MODE = "repository"

    with pytest.raises(ProductNotFoundError) as exc_info:
        tryon_service_repo.perform_tryon(
            product_id="non_existent_product",
            model_id="face1",
        )
    assert "not found in repository" in str(exc_info.value)


def test_tryon_service_repository_mode_missing_model_id(tryon_service_repo):
    """Test TryOnService automatically defaults model_id when omitted in repository mode."""
    settings = get_settings()
    settings.TRYON_MODE = "repository"

    image_bytes, mime = tryon_service_repo.perform_tryon(
        product_id="necklace1",
        model_id=None,
    )
    assert isinstance(image_bytes, bytes)
    assert len(image_bytes) > 0
    assert mime in ["image/png", "image/jpeg", "image/webp"]


def test_api_tryon_repository_endpoint_success(test_client):
    """Test POST /api/v1/tryon in Repository mode with model_id and product_id."""
    settings = get_settings()
    settings.TRYON_MODE = "repository"

    response = test_client.post(
        "/api/v1/tryon",
        data={"model_id": "face1", "product_id": "necklace1"},
    )
    assert response.status_code == 200
    assert response.headers["content-type"] in ["image/png", "image/jpeg", "image/webp"]
    assert len(response.content) > 0


def test_api_tryon_repository_endpoint_not_found(test_client):
    """Test POST /api/v1/tryon returns 404 for missing (model_id, product_id) combination."""
    settings = get_settings()
    settings.TRYON_MODE = "repository"

    response = test_client.post(
        "/api/v1/tryon",
        data={"model_id": "face1", "product_id": "invalid_necklace_xyz"},
    )
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()
