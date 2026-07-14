import uuid

from pydantic import BaseModel, Field

from app.utils.enums import AssetStatus, ProductCategory


class JewelleryAssetCreate(BaseModel):
    product_id: uuid.UUID | None = None
    variant_id: uuid.UUID | None = None
    category: ProductCategory
    material_tags: list[str] = Field(default_factory=list)
    anchor_config: dict = Field(default_factory=dict)
    scale_metadata: dict = Field(default_factory=dict)
    placement_metadata: dict = Field(default_factory=dict)
    custom_attributes: dict = Field(default_factory=dict)


class JewelleryAssetUpdate(BaseModel):
    material_tags: list[str] | None = None
    anchor_config: dict | None = None
    scale_metadata: dict | None = None
    placement_metadata: dict | None = None
    custom_attributes: dict | None = None
    status: AssetStatus | None = None


class JewelleryAssetOut(BaseModel):
    id: uuid.UUID
    tenant_id: uuid.UUID
    product_id: uuid.UUID | None
    variant_id: uuid.UUID | None
    category: ProductCategory
    glb_url: str
    thumbnail_url: str | None
    material_tags: list[str]
    anchor_config: dict
    scale_metadata: dict
    placement_metadata: dict
    custom_attributes: dict
    version: int
    status: AssetStatus

    model_config = {"from_attributes": True}
