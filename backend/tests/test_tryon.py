import io
from unittest.mock import MagicMock
import pytest
from fastapi.testclient import TestClient

from app.gemini.base import BaseImageEditor
from app.gemini.exceptions import GeminiAPIError, GeminiSafetyBlockError
from app.gemini.models import TryOnResult
from app.main import app
from app.services.asset_service import get_asset_service
from app.services.tryon_service import (
    InvalidImageError,
    ProductNotFoundError,
    TryOnService,
    TryOnServiceError,
    get_tryon_service,
)


@pytest.fixture
def mock_image_editor():
    mock = MagicMock(spec=BaseImageEditor)
    mock.edit_image.return_value = TryOnResult(
        image_bytes=b"generated_tryon_image_data_bytes",
        mime_type="image/png",
        model_name="gemini-2.5-flash-image",
    )
    return mock


from app.core.settings import get_settings


@pytest.fixture
def tryon_service(mock_image_editor):
    settings = get_settings()
    settings.TRYON_MODE = "live"
    asset_svc = get_asset_service()
    asset_svc.scan_assets()
    return TryOnService(
        asset_service=asset_svc,
        image_editor=mock_image_editor,
    )


from app.api.dependencies import get_tryon_service_dep


@pytest.fixture
def test_client(tryon_service):
    # Override get_tryon_service_dep dependency with fixture
    app.dependency_overrides[get_tryon_service_dep] = lambda: tryon_service
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


def test_tryon_service_success(tryon_service, mock_image_editor):
    """Test successful 6-step try-on workflow in TryOnService."""
    customer_bytes = b"fake_customer_photo_bytes"
    product_id = "ring1"

    image_bytes, mime = tryon_service.perform_tryon(
        customer_image_bytes=customer_bytes,
        product_id=product_id,
        customer_mime="image/jpeg",
    )

    assert image_bytes == b"generated_tryon_image_data_bytes"
    assert mime == "image/png"
    assert mock_image_editor.edit_image.called

    # Check edit_image arguments
    args, kwargs = mock_image_editor.edit_image.call_args
    assert kwargs["customer_image_bytes"] == customer_bytes
    assert kwargs["customer_mime"] == "image/jpeg"
    assert "Instruction:" in kwargs["prompt"] or "TASK:" in kwargs["prompt"]


def test_tryon_service_product_not_found(tryon_service):
    """Test TryOnService raises ProductNotFoundError for non-existent product ID."""
    with pytest.raises(ProductNotFoundError) as exc_info:
        tryon_service.perform_tryon(
            customer_image_bytes=b"fake_bytes",
            product_id="non_existent_product_999",
        )
    assert "non_existent_product_999" in str(exc_info.value)


def test_tryon_service_invalid_image_validation(tryon_service):
    """Test TryOnService validation for empty image bytes and invalid MIME types."""
    # Empty image bytes
    with pytest.raises(InvalidImageError):
        tryon_service.perform_tryon(
            customer_image_bytes=b"",
            product_id="ring1",
        )

    # Unsupported MIME type
    with pytest.raises(InvalidImageError):
        tryon_service.perform_tryon(
            customer_image_bytes=b"fake_bytes",
            product_id="ring1",
            customer_mime="application/pdf",
        )


def test_api_tryon_success(test_client):
    """Test POST /api/v1/tryon endpoint returns streaming image response."""
    customer_file = ("user_photo.jpg", b"customer_image_bytes_content", "image/jpeg")

    response = test_client.post(
        "/api/v1/tryon",
        files={"customer_image": customer_file},
        data={"product_id": "ring1"},
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"
    assert response.content == b"generated_tryon_image_data_bytes"


def test_api_tryon_product_not_found(test_client):
    """Test POST /api/v1/tryon returns 404 for invalid product_id."""
    customer_file = ("user_photo.jpg", b"customer_image_bytes_content", "image/jpeg")

    response = test_client.post(
        "/api/v1/tryon",
        files={"customer_image": customer_file},
        data={"product_id": "invalid_ring_xyz"},
    )

    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_api_tryon_invalid_image_upload(test_client):
    """Test POST /api/v1/tryon returns 400 for empty file upload."""
    empty_file = ("empty.jpg", b"", "image/jpeg")

    response = test_client.post(
        "/api/v1/tryon",
        files={"customer_image": empty_file},
        data={"product_id": "ring1"},
    )

    assert response.status_code == 400


def test_api_tryon_gemini_safety_block_handling(test_client, mock_image_editor):
    """Test POST /api/v1/tryon handles GeminiSafetyBlockError as 400."""
    mock_image_editor.edit_image.side_effect = GeminiSafetyBlockError("Image blocked by safety filters.")

    customer_file = ("user_photo.jpg", b"customer_image_bytes_content", "image/jpeg")

    response = test_client.post(
        "/api/v1/tryon",
        files={"customer_image": customer_file},
        data={"product_id": "ring1"},
    )

    assert response.status_code == 400
    assert "safety policy" in response.json()["detail"].lower()


def test_api_tryon_gemini_api_error_handling(test_client, mock_image_editor):
    """Test POST /api/v1/tryon handles GeminiAPIError as 502 Bad Gateway."""
    mock_image_editor.edit_image.side_effect = GeminiAPIError("Gemini API connection error.")

    customer_file = ("user_photo.jpg", b"customer_image_bytes_content", "image/jpeg")

    response = test_client.post(
        "/api/v1/tryon",
        files={"customer_image": customer_file},
        data={"product_id": "ring1"},
    )

    assert response.status_code == 502
    assert "service error" in response.json()["detail"].lower()
