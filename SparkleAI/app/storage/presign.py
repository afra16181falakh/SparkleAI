import asyncio

from botocore.exceptions import ClientError

from app.core.config import settings
from app.storage.s3_client import get_s3_client


def _presigned_post_sync(storage_key: str, content_type: str) -> dict:
    """Presigned POST is the primary browser upload path (see design notes
    in the project README): it lets us enforce content-length-range and a
    content-type prefix as S3-side policy conditions instead of trusting
    client-sent headers, and avoids the CORS preflight friction some
    S3-compatible providers have with signed-header PUT."""
    client = get_s3_client()
    return client.generate_presigned_post(
        Bucket=settings.S3_BUCKET_NAME,
        Key=storage_key,
        Fields={"Content-Type": content_type},
        Conditions=[
            {"Content-Type": content_type},
            ["content-length-range", 1, settings.MAX_UPLOAD_SIZE_BYTES],
        ],
        ExpiresIn=settings.PRESIGNED_URL_EXPIRE_SECONDS,
    )


def _presigned_put_sync(storage_key: str, content_type: str) -> str:
    """Secondary path for programmatic/API-key clients where a single PUT
    URL is simpler to integrate against than a multipart POST policy."""
    client = get_s3_client()
    return client.generate_presigned_url(
        "put_object",
        Params={"Bucket": settings.S3_BUCKET_NAME, "Key": storage_key, "ContentType": content_type},
        ExpiresIn=settings.PRESIGNED_URL_EXPIRE_SECONDS,
    )


def _object_exists_sync(storage_key: str) -> bool:
    client = get_s3_client()
    try:
        client.head_object(Bucket=settings.S3_BUCKET_NAME, Key=storage_key)
        return True
    except ClientError as exc:
        if exc.response.get("Error", {}).get("Code") in ("404", "NoSuchKey"):
            return False
        raise


def _public_url_sync(storage_key: str) -> str:
    base = (settings.S3_PUBLIC_BASE_URL or f"{settings.S3_ENDPOINT_URL}/{settings.S3_BUCKET_NAME}").rstrip("/")
    return f"{base}/{storage_key}"


async def generate_presigned_post(storage_key: str, content_type: str) -> dict:
    return await asyncio.to_thread(_presigned_post_sync, storage_key, content_type)


async def generate_presigned_put(storage_key: str, content_type: str) -> str:
    return await asyncio.to_thread(_presigned_put_sync, storage_key, content_type)


async def object_exists(storage_key: str) -> bool:
    return await asyncio.to_thread(_object_exists_sync, storage_key)


async def public_url_for_key(storage_key: str) -> str:
    return await asyncio.to_thread(_public_url_sync, storage_key)
