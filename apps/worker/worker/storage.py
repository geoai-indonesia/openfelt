"""S3/MinIO access for the worker (fetch raw uploads to parse)."""

import boto3
from botocore.client import Config

from . import config


def _client():
    return boto3.client(
        "s3",
        endpoint_url=config.S3_ENDPOINT_URL,
        aws_access_key_id=config.S3_ACCESS_KEY,
        aws_secret_access_key=config.S3_SECRET_KEY,
        region_name="us-east-1",
        config=Config(signature_version="s3v4"),
    )


def get_bytes_from_uri(uri: str) -> bytes:
    """Read an object stored as ``s3://bucket/key``."""
    rest = uri.removeprefix("s3://")
    bucket, _, key = rest.partition("/")
    obj = _client().get_object(Bucket=bucket, Key=key)
    return obj["Body"].read()
