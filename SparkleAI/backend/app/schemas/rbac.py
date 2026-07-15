import uuid

from pydantic import BaseModel


class PermissionOut(BaseModel):
    id: uuid.UUID
    code: str
    description: str | None

    model_config = {"from_attributes": True}


class RoleOut(BaseModel):
    id: uuid.UUID
    tenant_id: uuid.UUID | None
    name: str
    description: str | None
    is_system: bool

    model_config = {"from_attributes": True}
