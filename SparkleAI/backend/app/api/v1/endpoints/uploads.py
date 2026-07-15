from fastapi import APIRouter, Depends

from app.core.config import settings
from app.dependencies.db import DbSession
from app.dependencies.rbac import require_permission, require_tenant_scope
from app.dependencies.tenant import CurrentTenant
from app.schemas.upload import (
    ConfirmUploadRequest,
    ConfirmUploadResponse,
    PresignPostResponse,
    PresignPutResponse,
    PresignUploadRequest,
)
from app.services.upload_service import UploadService
from app.utils.permissions import Permission

router = APIRouter(
    prefix="/uploads",
    tags=["uploads"],
    dependencies=[Depends(require_tenant_scope), Depends(require_permission(Permission.UPLOAD_CREATE))],
)


@router.post("/presign", response_model=PresignPostResponse)
async def presign_upload(payload: PresignUploadRequest, session: DbSession, tenant_context: CurrentTenant) -> PresignPostResponse:
    """Primary browser upload path — presigned POST. See UploadService /
    app.storage.presign for why POST is preferred over PUT here."""
    post_data, storage_key = await UploadService(session).presign_post(
        tenant_context.tenant_id, payload.asset_id, payload.file_kind, payload.content_type
    )
    return PresignPostResponse(
        url=post_data["url"],
        fields=post_data["fields"],
        storage_key=storage_key,
        expires_in=settings.PRESIGNED_URL_EXPIRE_SECONDS,
    )


@router.post("/presign-put", response_model=PresignPutResponse)
async def presign_upload_put(payload: PresignUploadRequest, session: DbSession, tenant_context: CurrentTenant) -> PresignPutResponse:
    """Secondary path for programmatic/API-key clients (simpler than a
    multipart POST policy for non-browser integrations)."""
    url, storage_key = await UploadService(session).presign_put(
        tenant_context.tenant_id, payload.asset_id, payload.file_kind, payload.content_type
    )
    return PresignPutResponse(url=url, storage_key=storage_key, expires_in=settings.PRESIGNED_URL_EXPIRE_SECONDS)


@router.post("/confirm", response_model=ConfirmUploadResponse)
async def confirm_upload(payload: ConfirmUploadRequest, session: DbSession, tenant_context: CurrentTenant) -> ConfirmUploadResponse:
    url = await UploadService(session).confirm_upload(
        tenant_context.tenant_id, payload.asset_id, payload.file_kind, payload.storage_key, tenant_context.user_id
    )
    return ConfirmUploadResponse(asset_id=payload.asset_id, file_kind=payload.file_kind, url=url)
