from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field


class ProductCategory(str, Enum):
    NECKLACE = "necklace"
    EARRING = "earring"
    BRACELET = "bracelet"
    RING = "ring"

    @classmethod
    def normalize(cls, value: str) -> "ProductCategory":
        val = value.strip().lower()
        mapping = {
            "necklace": cls.NECKLACE,
            "necklaces": cls.NECKLACE,
            "earring": cls.EARRING,
            "earrings": cls.EARRING,
            "bracelet": cls.BRACELET,
            "bracelets": cls.BRACELET,
            "ring": cls.RING,
            "rings": cls.RING,
        }
        if val in mapping:
            return mapping[val]
        try:
            return cls(val)
        except ValueError:
            raise ValueError(f"Invalid category '{value}'. Must be one of {[e.value for e in cls]}")


class Point2D(BaseModel):
    x: float
    y: float


class Dimensions(BaseModel):
    original: Optional[List[int]] = None
    processed: Optional[List[int]] = None


class BoundingBox(BaseModel):
    x: int
    y: int
    width: int
    height: int


class RawProductMetadata(BaseModel):
    """Raw metadata loaded from product JSON files."""
    model_config = ConfigDict(extra="allow")

    id: str
    name: str
    category: str
    image: str
    preview: Optional[str] = None
    dimensions: Optional[Dimensions] = None
    visible_bbox: Optional[BoundingBox] = None
    anchor: Optional[Point2D] = None
    pivot: Optional[Point2D] = None
    left_anchor: Optional[Point2D] = None
    right_anchor: Optional[Point2D] = None
    left_wrist_anchor: Optional[Point2D] = None
    right_wrist_anchor: Optional[Point2D] = None
    supported_fingers: Optional[List[str]] = None
    default_scale: Optional[float] = 1.0
    placement: Optional[Dict[str, Any]] = None


class NormalizedMetadata(BaseModel):
    """Clean internal metadata model independent of legacy overlay engines."""
    model_config = ConfigDict(extra="allow")

    dimensions: Optional[Dict[str, List[int]]] = None
    bounding_box: Optional[Dict[str, int]] = None
    anchors: Dict[str, Dict[str, float]] = Field(default_factory=dict)
    default_scale: float = 1.0
    supported_locations: Optional[List[str]] = None
    extra_properties: Dict[str, Any] = Field(default_factory=dict)
    raw_metadata: Dict[str, Any] = Field(default_factory=dict)


class Product(BaseModel):
    """Product model containing metadata and web-accessible asset URLs."""
    id: str
    name: str
    category: ProductCategory
    image_url: str
    preview_url: Optional[str] = None
    metadata: NormalizedMetadata
    is_valid: bool = True


class ProductListResponse(BaseModel):
    """Response model for product list queries."""
    total: int
    products: List[Product]


class CategoryListResponse(BaseModel):
    """Response model for listing available product categories."""
    total: int
    categories: List[ProductCategory]
