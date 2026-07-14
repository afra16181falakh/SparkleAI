import uuid
from decimal import Decimal

from pydantic import BaseModel, Field

from app.utils.enums import ProductStatus


class ProductVariantCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    sku_suffix: str = Field(min_length=1, max_length=50)
    attributes: dict = Field(default_factory=dict)
    price_override: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    status: ProductStatus = ProductStatus.DRAFT


class ProductVariantUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    attributes: dict | None = None
    price_override: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    status: ProductStatus | None = None


class ProductVariantOut(BaseModel):
    id: uuid.UUID
    tenant_id: uuid.UUID
    product_id: uuid.UUID
    name: str
    sku_suffix: str
    attributes: dict
    price_override: Decimal | None
    currency: str | None
    status: ProductStatus

    model_config = {"from_attributes": True}
