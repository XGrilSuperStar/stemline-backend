import logging
import os

import boto3
from botocore.config import Config as BotoConfig

logger = logging.getLogger(__name__)


# Cloudflare R2 (S3-compatible object storage) — stem zips and saved
# single-instrument files live here instead of Railway's local disk volume.
# A fixed-size disk volume doesn't scale once real users are splitting
# thousands of songs; R2 is billed per byte stored with no egress fee, so
# storage cost tracks actual usage instead of a flat monthly cap.
R2_ACCOUNT_ID = os.getenv("R2_ACCOUNT_ID")

R2_ACCESS_KEY_ID = os.getenv("R2_ACCESS_KEY_ID")

R2_SECRET_ACCESS_KEY = os.getenv("R2_SECRET_ACCESS_KEY")

R2_BUCKET_NAME = os.getenv("R2_BUCKET_NAME")

R2_ENDPOINT_URL = os.getenv("R2_ENDPOINT_URL")

r2_client = None

if R2_ACCESS_KEY_ID and R2_SECRET_ACCESS_KEY and R2_ENDPOINT_URL and R2_BUCKET_NAME:
    r2_client = boto3.client(
        "s3",
        endpoint_url=R2_ENDPOINT_URL,
        aws_access_key_id=R2_ACCESS_KEY_ID,
        aws_secret_access_key=R2_SECRET_ACCESS_KEY,
        config=BotoConfig(signature_version="s3v4"),
        region_name="auto",
    )
    logger.info("R2 storage configured — new stem saves will go to R2 instead of local disk.")
else:
    logger.warning("R2 credentials not fully set — stem storage will fail until R2_ACCOUNT_ID/R2_ACCESS_KEY_ID/R2_SECRET_ACCESS_KEY/R2_BUCKET_NAME/R2_ENDPOINT_URL are set.")

def r2_upload_bytes(key: str, data: bytes):
    r2_client.put_object(Bucket=R2_BUCKET_NAME, Key=key, Body=data)

def r2_download_bytes(key: str) -> bytes:
    obj = r2_client.get_object(Bucket=R2_BUCKET_NAME, Key=key)
    return obj["Body"].read()

def r2_delete(key: str):
    r2_client.delete_object(Bucket=R2_BUCKET_NAME, Key=key)

def is_r2_key(path_or_key: str) -> bool:
    # Splits made before this migration have zip_path set to an absolute
    # local filesystem path (starts with "/"), e.g. "/data/stemline_uploads/...".
    # Splits made after it store a plain R2 object key with no leading
    # slash, e.g. "splits/abc123_stems.zip". This lets old rows keep
    # reading from local disk while everything new goes through R2.
    return bool(path_or_key) and not path_or_key.startswith("/")
