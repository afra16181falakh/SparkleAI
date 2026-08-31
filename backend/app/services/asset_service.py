import json
from pathlib import Path
from typing import Dict, List, Optional, Set
from pydantic import ValidationError

from app.core.logging import get_logger
from app.core.settings import get_settings
from app.schemas.product import (
    NormalizedMetadata,
    Product,
    ProductCategory,
    RawProductMetadata,
)

logger = get_logger(__name__)

# Strict category folder mapping under assets_dir
CATEGORY_FOLDERS: Dict[str, ProductCategory] = {
    "necklaces": ProductCategory.NECKLACE,
    "earrings": ProductCategory.EARRING,
    "bracelets": ProductCategory.BRACELET,
    "rings": ProductCategory.RING,
}


class AssetService:
    """
    Asset Management Service that scans product assets on startup, validates files,
    constructs normalized internal metadata models, caches products in memory, and serves catalog queries.
    """

    def __init__(self, assets_dir: Optional[Path] = None, base_url: Optional[str] = None):
        settings = get_settings()
        self.assets_dir: Path = Path(assets_dir or settings.ASSETS_DIR)
        self.base_url: str = (base_url or settings.ASSETS_BASE_URL).rstrip("/")
        
        self._products: Dict[str, Product] = {}
        self._categories: Set[ProductCategory] = set()

    def scan_assets(self) -> List[Product]:
        """
        Scans strict asset category directories for metadata JSON files,
        validates files, builds normalized models, and caches them in memory.
        """
        logger.info(f"Scanning asset catalog from directory: {self.assets_dir.resolve()}")
        
        new_products: Dict[str, Product] = {}
        new_categories: Set[ProductCategory] = set()

        if not self.assets_dir.exists():
            logger.error(f"Asset directory does not exist: {self.assets_dir.resolve()}")
            self._products = {}
            self._categories = set()
            return []

        # Iterate strictly over defined category folders
        for folder_name, expected_category in CATEGORY_FOLDERS.items():
            category_dir = self.assets_dir / folder_name
            if not category_dir.exists() or not category_dir.is_dir():
                logger.warning(f"Category folder '{folder_name}' not found at {category_dir}")
                continue

            # Find all JSON metadata files in category folder (or subdirectories)
            json_files = list(category_dir.glob("*.json")) + list(category_dir.glob("*/*.json"))
            for json_file in sorted(set(json_files)):
                product = self._process_metadata_file(json_file, expected_category)
                if product:
                    if product.id in new_products:
                        logger.warning(f"Duplicate product ID '{product.id}' found at {json_file}. Overwriting previous entry.")
                    new_products[product.id] = product
                    new_categories.add(product.category)

        self._products = new_products
        self._categories = new_categories

        logger.info(f"Asset scan complete. Loaded {len(self._products)} products across {len(self._categories)} categories.")
        return list(self._products.values())

    def reload(self) -> List[Product]:
        """Re-scans asset files from disk and refreshes the in-memory cache."""
        logger.info("Reloading asset catalog cache...")
        return self.scan_assets()

    def list_products(self, category: Optional[ProductCategory] = None) -> List[Product]:
        """Retrieves cached products, optionally filtered by category."""
        products = list(self._products.values())
        if category:
            products = [p for p in products if p.category == category]
        return products

    def get_product_by_id(self, product_id: str) -> Optional[Product]:
        """Retrieves a single cached product by its ID."""
        return self._products.get(product_id)

    def list_categories(self) -> List[ProductCategory]:
        """Retrieves available product categories sorted by value."""
        return sorted(list(self._categories), key=lambda c: c.value)

    def _process_metadata_file(self, json_path: Path, folder_category: ProductCategory) -> Optional[Product]:
        """Loads and validates a single metadata JSON file."""
        try:
            with open(json_path, "r", encoding="utf-8") as f:
                raw_data = json.load(f)
        except Exception as e:
            logger.error(f"Failed to parse JSON file '{json_path}': {e}")
            return None

        # Validate with RawProductMetadata schema
        try:
            raw_meta = RawProductMetadata.model_validate(raw_data)
        except ValidationError as ve:
            logger.error(f"Invalid product metadata in '{json_path}': {ve}")
            return None

        # Validate category consistency
        try:
            meta_category = ProductCategory.normalize(raw_meta.category)
        except ValueError as ve:
            logger.error(f"Invalid category in product '{raw_meta.id}' ({json_path}): {ve}")
            return None

        if meta_category != folder_category:
            logger.warning(
                f"Product '{raw_meta.id}' category '{meta_category.value}' differs from folder category '{folder_category.value}'"
            )

        # Validate required image file on disk (with fallback to preview image if processed png missing)
        parent_dir = json_path.parent
        image_path = parent_dir / raw_meta.image
        if not image_path.exists() and raw_meta.preview:
            preview_path = parent_dir / raw_meta.preview
            if preview_path.exists():
                image_path = preview_path

        if not image_path.exists():
            logger.error(
                f"Invalid product '{raw_meta.id}': required image file '{raw_meta.image}' not found at {image_path}"
            )
            return None

        # Construct image URL path (e.g. /assets/rings/ring1_processed.png)
        rel_image_path = image_path.relative_to(self.assets_dir).as_posix()
        image_url = f"{self.base_url}/{rel_image_path}"

        # Validate optional preview image file
        preview_url: Optional[str] = None
        preview_filename = raw_meta.preview or f"{raw_meta.id}_preview.png"
        preview_path = parent_dir / preview_filename
        
        if preview_path.exists():
            rel_preview_path = preview_path.relative_to(self.assets_dir).as_posix()
            preview_url = f"{self.base_url}/{rel_preview_path}"
        else:
            if raw_meta.preview:
                logger.warning(
                    f"Product '{raw_meta.id}': optional preview file '{raw_meta.preview}' referenced in metadata but not found on disk at {preview_path}"
                )

        # Build normalized internal metadata model
        normalized_meta = self._normalize_metadata(raw_meta, raw_data)

        return Product(
            id=raw_meta.id,
            name=raw_meta.name,
            category=meta_category,
            image_url=image_url,
            preview_url=preview_url,
            metadata=normalized_meta,
            is_valid=True,
        )

    def _normalize_metadata(self, raw_meta: RawProductMetadata, raw_dict: Dict) -> NormalizedMetadata:
        """Constructs a normalized, engine-independent metadata model."""
        anchors: Dict[str, Dict[str, float]] = {}

        def add_anchor(name: str, pt):
            if pt:
                anchors[name] = {"x": pt.x, "y": pt.y}

        add_anchor("anchor", raw_meta.anchor)
        add_anchor("pivot", raw_meta.pivot)
        add_anchor("left_anchor", raw_meta.left_anchor)
        add_anchor("right_anchor", raw_meta.right_anchor)
        add_anchor("left_wrist_anchor", raw_meta.left_wrist_anchor)
        add_anchor("right_wrist_anchor", raw_meta.right_wrist_anchor)

        dimensions_dict = None
        if raw_meta.dimensions:
            dimensions_dict = {}
            if raw_meta.dimensions.original:
                dimensions_dict["original"] = raw_meta.dimensions.original
            if raw_meta.dimensions.processed:
                dimensions_dict["processed"] = raw_meta.dimensions.processed

        bbox_dict = None
        if raw_meta.visible_bbox:
            bbox_dict = raw_meta.visible_bbox.model_dump()

        extra_props = {}
        if raw_meta.placement:
            extra_props["placement"] = raw_meta.placement

        return NormalizedMetadata(
            dimensions=dimensions_dict,
            bounding_box=bbox_dict,
            anchors=anchors,
            default_scale=raw_meta.default_scale or 1.0,
            supported_locations=raw_meta.supported_fingers,
            extra_properties=extra_props,
            raw_metadata=raw_dict,
        )


# Singleton instance
_asset_service_instance: Optional[AssetService] = None


def get_asset_service() -> AssetService:
    """FastAPI dependency or direct accessor for singleton AssetService."""
    global _asset_service_instance
    if _asset_service_instance is None:
        _asset_service_instance = AssetService()
    return _asset_service_instance
