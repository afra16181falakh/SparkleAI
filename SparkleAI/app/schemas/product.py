import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field

from app.utils.enums import ProductCategory, ProductStatus


class ProductCreate(BaseModel):
    sku: str = Field(min_length=1, max_length=100)
    name: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=4000)
    category: ProductCategory
    price: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    currency: str = Field(default="USD", min_length=3, max_length=3)
    status: ProductStatus = ProductStatus.DRAFT
    thumbnail_url: str | None = None


class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=4000)
    category: ProductCategory | None = None
    price: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    status: ProductStatus | None = None
    thumbnail_url: str | None = None


class ProductOut(BaseModel):
    id: uuid.UUID
    tenant_id: uuid.UUID
    sku: str
    name: str
    description: str | None
    category: ProductCategory
    price: Decimal
    currency: str
    status: ProductStatus
    thumbnail_url: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ProductFilterParams:
    def __init__(
        self,
        category: ProductCategory | None = None,
        status: ProductStatus | None = None,
        search: str | None = None,
        sort_by: str = "created_at",
        sort_dir: str = "desc",
    ):
        self.category = category
        self.status = status
        self.search = search
        self.sort_by = sort_by if sort_by in {"created_at", "name", "price", "sku"} else "created_at"
        self.sort_dir = sort_dir if sort_dir in {"asc", "desc"} else "desc"
