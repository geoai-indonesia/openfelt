"""S3/MinIO object storage for raw uploads (boto3)."""

import boto3
from botocore.client import Config

from .config import settings


def _client():
    return boto3.client(
        "s3",
        endpoint_url=settings.s3_endpoint_url,
        aws_access_key_id=settings.s3_access_key,
        aws_secret_access_key=settings.s3_secret_key,
        region_name="us-east-1",
        config=Config(signature_version="s3v4"),
    )


def put_bytes(key: str, data: bytes, content_type: str | None = None) -> str:
    """Store an object; return its ``s3://bucket/key`` URI."""
    _client().put_object(
        Bucket=settings.s3_bucket,
        Key=key,
        Body=data,
        ContentType=content_type or "application/octet-stream",
    )
    return f"s3://{settings.s3_bucket}/{key}"
