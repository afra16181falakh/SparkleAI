from pathlib import Path
from typing import Optional, Tuple

from app.core.logging import get_logger
from app.core.settings import get_settings
from app.gemini.base import BaseImageEditor
from app.gemini.image_editor import GeminiImageEditor
from app.prompts.builder import PromptBuilder, get_prompt_builder
from app.prompts.models import PromptContext, PromptOptions
from app.schemas.product import Product, ProductCategory
from app.services.asset_service import AssetService, get_asset_service
from app.services.tryon_repository_service import (
    TryOnRepositoryService,
    get_tryon_repository_service,
)

logger = get_logger(__name__)


class TryOnServiceError(Exception):
    """Base exception for TryOnService errors."""
    pass


class ProductNotFoundError(TryOnServiceError):
    """Raised when the requested product ID or (model_id, product_id) combination is not found."""
    def __init__(self, product_id: str):
        self.product_id = product_id
        super().__init__(f"Product '{product_id}' not found.")


class InvalidImageError(TryOnServiceError):
    """Raised when customer image bytes or format is invalid."""
    pass


# Map ProductCategory enum to asset directory folder names
CATEGORY_DIR_MAP = {
    ProductCategory.NECKLACE: "necklaces",
    ProductCategory.EARRING: "earrings",
    ProductCategory.BRACELET: "bracelets",
    ProductCategory.RING: "rings",
}


class TryOnService:
    """
    Orchestration service coordinating AssetService, PromptBuilder, GeminiImageEditor,
    and TryOnRepositoryService to perform AI Virtual Jewellery Try-On.
    """

    def __init__(
        self,
        asset_service: Optional[AssetService] = None,
        prompt_builder: Optional[PromptBuilder] = None,
        image_editor: Optional[BaseImageEditor] = None,
        repository_service: Optional[TryOnRepositoryService] = None,
    ):
        self.settings = get_settings()
        self.asset_service = asset_service or get_asset_service()
        self.prompt_builder = prompt_builder or get_prompt_builder()
        self.image_editor = image_editor or GeminiImageEditor()
        self.repository_service = repository_service or get_tryon_repository_service()

    def perform_tryon(
        self,
        product_id: str,
        customer_image_bytes: Optional[bytes] = None,
        model_id: Optional[str] = None,
        customer_mime: str = "image/jpeg",
        options: Optional[PromptOptions] = None,
    ) -> Tuple[bytes, str]:
        """
        Executes virtual try-on request.
        
        Repository Mode (TRYON_MODE="repository"):
        - Retrieves pre-generated image for (model_id, product_id) from local manifest repository.
        
        Live Mode (TRYON_MODE="live"):
        - Coordinates 6-step Gemini AI editing pipeline.
        """
        mode = self.settings.TRYON_MODE.lower().strip()

        # Branch 1: Repository Mode Execution Path
        if mode == "repository":
            if not model_id or not model_id.strip():
                # Derive smart default model_id if not provided
                if any(k in product_id.lower() for k in ["bracelet", "ring", "hand", "b1", "b2", "b3", "ring1"]):
                    model_id = "hand1"
                else:
                    model_id = "face1"

            logger.info(f"Repository Mode: Fetching pre-generated try-on image for (model_id='{model_id}', product_id='{product_id}')...")
            cached_result = self.repository_service.get_tryon_image(model_id=model_id, product_id=product_id)
            
            if not cached_result:
                logger.error(f"Repository Mode: Combination (model='{model_id}', product='{product_id}') not found in manifest.")
                raise ProductNotFoundError(f"Try-on image for model '{model_id}' and product '{product_id}' not found in repository.")

            image_bytes, mime_type = cached_result
            logger.info(f"Repository Mode: Served cached image for (model='{model_id}', product='{product_id}').")
            return image_bytes, mime_type

        # Branch 2: Live Gemini AI Execution Path
        # Step 1: Validate request inputs
        self._validate_request(customer_image_bytes, customer_mime, product_id)

        # Step 2: Load product from AssetService
        product = self.asset_service.get_product_by_id(product_id)
        if not product:
            logger.error(f"Live Try-on failed: Product '{product_id}' not found in AssetService.")
            raise ProductNotFoundError(product_id)

        logger.info(f"Initiating Live Gemini try-on workflow for product '{product.name}' ({product.id})...")

        # Step 3: Generate editing prompt using PromptBuilder
        prompt_context = PromptContext(
            product_id=product.id,
            product_name=product.name,
            category=product.category,
        )
        prompt_result = self.prompt_builder.build(prompt_context, options)
        logger.debug(f"Generated prompt ({prompt_result.word_count} words):\n{prompt_result.prompt}")

        # Step 4: Load jewellery PNG from disk
        jewellery_bytes, jewellery_mime = self._load_jewellery_bytes(product)

        # Step 5: Invoke GeminiImageEditor.edit_image()
        logger.info(f"Calling GeminiImageEditor for product '{product.id}'...")
        tryon_result = self.image_editor.edit_image(
            customer_image_bytes=customer_image_bytes,
            reference_jewelry_bytes=jewellery_bytes,
            prompt=prompt_result.prompt,
            customer_mime=customer_mime,
            jewelry_mime=jewellery_mime,
        )

        # Step 6: Return generated image bytes and MIME type
        if not tryon_result.image_bytes:
            logger.error(f"Gemini returned result without image bytes for product '{product_id}'.")
            raise TryOnServiceError("Gemini service failed to return generated image output.")

        logger.info(f"Live try-on workflow completed successfully for product '{product_id}'.")
        return tryon_result.image_bytes, tryon_result.mime_type

    def _validate_request(self, customer_bytes: Optional[bytes], customer_mime: str, product_id: str) -> None:
        """Validates input customer image and product ID for Live mode."""
        if not product_id or not product_id.strip():
            raise TryOnServiceError("product_id cannot be empty.")

        if not customer_bytes or len(customer_bytes) == 0:
            raise InvalidImageError("Uploaded customer image is empty.")

        valid_mimes = ["image/jpeg", "image/png", "image/webp", "image/jpg"]
        if customer_mime.lower() not in valid_mimes:
            raise InvalidImageError(f"Unsupported image format '{customer_mime}'. Must be JPEG, PNG, or WebP.")

    def _load_jewellery_bytes(self, product: Product) -> Tuple[bytes, str]:
        """Loads reference jewellery image file bytes from disk."""
        folder_name = CATEGORY_DIR_MAP.get(product.category, product.category.value)
        image_filename = product.metadata.raw_metadata.get("image")
        
        if not image_filename:
            raise TryOnServiceError(f"Product '{product.id}' metadata is missing 'image' filename reference.")

        jewellery_path = self.asset_service.assets_dir / folder_name / image_filename
        if not jewellery_path.exists():
            found_files = list(self.asset_service.assets_dir.glob(f"**/{image_filename}"))
            if found_files:
                jewellery_path = found_files[0]
            else:
                logger.error(f"Jewellery image file '{image_filename}' not found at {jewellery_path}")
                raise TryOnServiceError(f"Reference jewellery image file '{image_filename}' not found on disk.")

        mime = "image/png"
        suffix = jewellery_path.suffix.lower()
        if suffix in [".jpg", ".jpeg"]:
            mime = "image/jpeg"
        elif suffix == ".webp":
            mime = "image/webp"

        try:
            jewellery_bytes = jewellery_path.read_bytes()
            return jewellery_bytes, mime
        except Exception as e:
            logger.error(f"Failed to read jewellery image from {jewellery_path}: {e}")
            raise TryOnServiceError(f"Failed to read reference image for product '{product.id}': {str(e)}")


# Singleton instance
_tryon_service_instance: Optional[TryOnService] = None


def get_tryon_service() -> TryOnService:
    """FastAPI dependency or singleton accessor for TryOnService."""
    global _tryon_service_instance
    if _tryon_service_instance is None:
        _tryon_service_instance = TryOnService()
    return _tryon_service_instance
