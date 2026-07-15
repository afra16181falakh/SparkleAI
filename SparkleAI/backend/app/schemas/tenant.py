import uuid
from datetime import datetime

from pydantic import BaseModel, Field

from app.utils.enums import TenantStatus


class TenantCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    slug: str = Field(min_length=1, max_length=100, pattern=r"^[a-z0-9-]+$")
    plan: str = "free"


class TenantUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    status: TenantStatus | None = None
    plan: str | None = None


class TenantOut(BaseModel):
    id: uuid.UUID
    name: str
    slug: str
    status: TenantStatus
    plan: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class BrandProfileCreate(BaseModel):
    display_name: str = Field(min_length=1, max_length=255)
    logo_url: str | None = None
    primary_color: str | None = Field(default=None, max_length=7)
    contact_email: str | None = None
    website_url: str | None = None


class BrandProfileUpdate(BaseModel):
    display_name: str | None = Field(default=None, min_length=1, max_length=255)
    logo_url: str | None = None
    primary_color: str | None = Field(default=None, max_length=7)
    contact_email: str | None = None
    website_url: str | None = None


class BrandProfileOut(BaseModel):
    id: uuid.UUID
    tenant_id: uuid.UUID
    display_name: str
    logo_url: str | None
    primary_color: str | None
    contact_email: str | None
    website_url: str | None

    model_config = {"from_attributes": True}
