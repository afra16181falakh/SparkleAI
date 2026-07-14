import uuid

_EXTENSION_BY_KIND = {
    "glb": ".glb",
    "thumbnail": ".jpg",
}


def build_asset_key(tenant_id: uuid.UUID, asset_id: uuid.UUID, file_kind: str) -> str:
    """Each upload gets a fresh unique path segment rather than a fixed
    filename — sidesteps races between presign and confirm, and keeps every
    historical upload addressable even after the asset's `version` counter
    moves on. tenant_id is embedded directly in the key so bucket policies
    or prefix-based access rules can enforce isolation at the storage layer
    as a second line of defense, not just in the application."""
    extension = _EXTENSION_BY_KIND[file_kind]
    return f"tenants/{tenant_id}/assets/{asset_id}/{uuid.uuid4()}{extension}"
