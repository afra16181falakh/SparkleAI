from functools import lru_cache

import boto3
from botocore.client import BaseClient
from botocore.config import Config as BotoConfig

from app.core.config import settings


@lru_cache
def get_s3_client() -> BaseClient:
    return boto3.client(
        "s3",
        endpoint_url=settings.S3_ENDPOINT_URL,
        region_name=settings.S3_REGION,
        aws_access_key_id=settings.S3_ACCESS_KEY_ID,
        aws_secret_access_key=settings.S3_SECRET_ACCESS_KEY,
        use_ssl=settings.S3_USE_SSL,
        config=BotoConfig(signature_version="s3v4", retries={"max_attempts": 2}),
    )
