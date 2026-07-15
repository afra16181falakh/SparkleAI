import uuid
from typing import Literal

from pydantic import BaseModel

FileKind = Literal["glb", "thumbnail"]


class PresignUploadRequest(BaseModel):
    asset_id: uuid.UUID
    file_kind: FileKind
    content_type: str


class PresignPostResponse(BaseModel):
    """Primary browser upload path: S3 presigned POST. `fields` must be sent
    as multipart form fields alongside the file in the POST to `url`."""

    url: str
    fields: dict[str, str]
    storage_key: str
    expires_in: int


class PresignPutResponse(BaseModel):
    """Secondary path for programmatic/API-key clients: a single presigned
    PUT URL, body = raw file bytes."""

    url: str
    storage_key: str
    expires_in: int


class ConfirmUploadRequest(BaseModel):
    asset_id: uuid.UUID
    file_kind: FileKind
    storage_key: str


class ConfirmUploadResponse(BaseModel):
    asset_id: uuid.UUID
    file_kind: FileKind
    url: str
