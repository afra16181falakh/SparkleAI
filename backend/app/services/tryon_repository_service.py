import json
from pathlib import Path
from typing import Dict, Optional, Set, Tuple

from app.core.logging import get_logger
from app.core.settings import get_settings

logger = get_logger(__name__)


class TryOnRepositoryService:
    """
    Service responsible for serving pre-generated try-on images from local repository storage
    based on model_id and product_id combinations defined in manifest.json.
    """

    def __init__(self, repo_dir: Optional[Path] = None):
        settings = get_settings()
        self.repo_dir: Path = Path(repo_dir or settings.TRYON_REPOSITORY_DIR)
        # In-memory lookup mapping (model_id, product_id) -> validated file Path
        self._repository: Dict[Tuple[str, str], Path] = {}
        self._loaded: bool = False

    def load_repository(self) -> int:
        """
        Loads and validates manifest.json from tryon_repository directory once at startup.
        Builds in-memory lookup mapping (model_id, product_id) -> Path.
        """
        logger.info(f"Loading Try-On Repository from: {self.repo_dir.resolve()}")
        
        manifest_path = self.repo_dir / "manifest.json"
        if not manifest_path.exists():
            alt_path = Path(__file__).parent.parent.parent / self.repo_dir / "manifest.json"
            if alt_path.exists():
                manifest_path = alt_path
                self.repo_dir = alt_path.parent

        if not manifest_path.exists():
            logger.error(f"Try-On Repository manifest not found at: {manifest_path.resolve()}")
            self._repository = {}
            self._loaded = True
            return 0

        try:
            with open(manifest_path, "r", encoding="utf-8") as f:
                raw_manifest = json.load(f)
        except Exception as e:
            logger.error(f"Failed to parse repository manifest.json at {manifest_path}: {e}")
            self._repository = {}
            self._loaded = True
            return 0

        new_repository: Dict[Tuple[str, str], Path] = {}
        model_ids: Set[str] = set()

        for model_id, products in raw_manifest.items():
            if not isinstance(products, dict):
                continue
            
            clean_model_id = str(model_id).strip()
            
            for product_id, img_path_str in products.items():
                clean_product_id = str(product_id).strip()
                target_path = Path(img_path_str)

                if not target_path.exists():
                    rel_path = self.repo_dir / target_path.name
                    if rel_path.exists():
                        target_path = rel_path

                if not target_path.exists():
                    logger.error(
                        f"Repository manifest item missing file on disk: model='{clean_model_id}', product='{clean_product_id}', path='{img_path_str}'"
                    )
                    continue

                new_repository[(clean_model_id, clean_product_id)] = target_path
                model_ids.add(clean_model_id)

        self._repository = new_repository
        self._loaded = True

        logger.info(
            f"TryOnRepository loaded {len(self._repository)} pre-generated try-on images across {len(model_ids)} model IDs."
        )
        return len(self._repository)

    def get_tryon_image(self, model_id: Optional[str], product_id: str) -> Optional[Tuple[bytes, str]]:
        """
        Retrieves pre-generated try-on image bytes and MIME type for a (model_id, product_id) combination.
        Supports intelligent alias mapping while returning None for invalid product IDs.
        """
        if not self._loaded:
            self.load_repository()

        clean_prod = (product_id or "").strip()
        clean_model = (model_id or "").strip()

        # Step 1: Default model_id if empty
        if not clean_model:
            if any(k in clean_prod.lower() for k in ["bracelet", "ring", "hand"]):
                clean_model = "hand1"
            else:
                clean_model = "face4"

        # Step 2: Check exact key (model_id, product_id)
        image_path = self._repository.get((clean_model, clean_prod))

        # Step 3: Check fallback model_id (e.g. face4 -> face1) if model_id is specified
        if not image_path and clean_model not in ["face1", "hand1", "face5"]:
            fallback_model = "hand1" if any(k in clean_prod.lower() for k in ["bracelet", "ring", "hand"]) else "face1"
            image_path = self._repository.get((fallback_model, clean_prod))

        # Step 4: Product Alias Fallbacks
        if not image_path:
            alias_map = {
                "necklace1": ["necklace1", "diamond"],
                "necklace2": ["necklace2", "bridal", "emerald", "gold"],
                "necklace3": ["necklace3", "simple_pendant"],
                "bridal": ["bridal", "emerald", "gold", "necklace2"],
                "gold": ["gold", "bridal", "emerald", "necklace2"],
                "emerald": ["emerald", "bridal", "gold", "necklace2"],
                "diamond": ["diamond", "necklace1"],
                "simple_pendant": ["simple_pendant", "necklace3"],
                "bracelet1": ["bracelet1", "bracelet2"],
                "bracelet2": ["bracelet2", "bracelet1"],
                "bracelet3": ["bracelet3"],
                "bracelet4": ["bracelet4", "bracelet3"],
                "ring1": ["ring1", "ring2", "bracelet2"],
                "ring2": ["ring2", "ring1"],
                "ring3": ["ring1"],
                "ring4": ["ring2"],
                "ring5": ["ring1"],
            }
            possible_aliases = alias_map.get(clean_prod.lower(), [])
            
            # Check aliases under clean_model first, then fallback models
            models_to_check = [clean_model]
            if clean_model not in ["face1", "hand1", "face5"]:
                models_to_check.append("hand1" if any(k in clean_prod.lower() for k in ["bracelet", "ring", "hand"]) else "face1")
            
            for m in models_to_check:
                for alias in possible_aliases:
                    image_path = self._repository.get((m, alias))
                    if image_path:
                        break
                if image_path:
                    break

        if not image_path or not image_path.exists():
            return None

        mime_type = "image/png"
        suffix = image_path.suffix.lower()
        if suffix in [".jpg", ".jpeg"]:
            mime_type = "image/jpeg"
        elif suffix == ".webp":
            mime_type = "image/webp"
        elif suffix == ".mp4":
            mime_type = "video/mp4"
        elif suffix == ".webm":
            mime_type = "video/webm"
        elif suffix in [".mov", ".qt"]:
            mime_type = "video/quicktime"

        try:
            image_bytes = image_path.read_bytes()
            return image_bytes, mime_type
        except Exception as e:
            logger.error(f"Failed to read image from repository path '{image_path}': {e}")
            return None


# Singleton instance
_tryon_repo_instance: Optional[TryOnRepositoryService] = None


def get_tryon_repository_service() -> TryOnRepositoryService:
    """FastAPI dependency or singleton accessor for TryOnRepositoryService."""
    global _tryon_repo_instance
    if _tryon_repo_instance is None:
        _tryon_repo_instance = TryOnRepositoryService()
    return _tryon_repo_instance
