import uuid

from app.core.exceptions import UnprocessableEntityError
from app.repositories.asset_repository import AssetRepository
from app.services.asset_service import AssetService
from app.services.audit_service import AuditService
from app.storage import presign
from app.storage.key_builder import build_asset_key
from app.utils.enums import ActorType, AssetStatus


class UploadService:
    def __init__(self, session):
        self.session = session
        self.asset_service = AssetService(session)
        self.asset_repo = AssetRepository(session)
        self.audit = AuditService(session)

    async def presign_post(
        self, tenant_id: uuid.UUID, asset_id: uuid.UUID, file_kind: str, content_type: str
    ) -> tuple[dict, str]:
        await self.asset_service.get_asset_or_404(tenant_id, asset_id)
        storage_key = build_asset_key(tenant_id, asset_id, file_kind)
        post_data = await presign.generate_presigned_post(storage_key, content_type)
        return post_data, storage_key

    async def presign_put(
        self, tenant_id: uuid.UUID, asset_id: uuid.UUID, file_kind: str, content_type: str
    ) -> tuple[str, str]:
        await self.asset_service.get_asset_or_404(tenant_id, asset_id)
        storage_key = build_asset_key(tenant_id, asset_id, file_kind)
        url = await presign.generate_presigned_put(storage_key, content_type)
        return url, storage_key

    async def confirm_upload(
        self, tenant_id: uuid.UUID, asset_id: uuid.UUID, file_kind: str, storage_key: str, actor_user_id: uuid.UUID | None
    ) -> str:
        asset = await self.asset_service.get_asset_or_404(tenant_id, asset_id)

        # storage_key must be under this asset's own prefix — a client can't
        # confirm an arbitrary key it didn't just get presigned for.
        expected_prefix = f"tenants/{tenant_id}/assets/{asset_id}/"
        if not storage_key.startswith(expected_prefix):
            raise UnprocessableEntityError("storage_key does not belong to this asset")

        if not await presign.object_exists(storage_key):
            raise UnprocessableEntityError("Uploaded object not found in storage — upload may have failed")

        url = await presign.public_url_for_key(storage_key)

        if file_kind == "glb":
            if asset.glb_storage_key:
                asset.version += 1
            asset.glb_url = url
            asset.glb_storage_key = storage_key
            asset.status = AssetStatus.ACTIVE
        else:
            asset.thumbnail_url = url
            asset.thumbnail_storage_key = storage_key

        await self.asset_repo.flush()

        self.audit.record(
            tenant_id=tenant_id,
            actor_user_id=actor_user_id,
            actor_type=ActorType.USER if actor_user_id else ActorType.API_KEY,
            action="asset.upload_confirmed",
            entity_type="jewellery_asset",
            entity_id=asset.id,
            after_state={"file_kind": file_kind, "storage_key": storage_key, "version": asset.version},
        )
        return url
