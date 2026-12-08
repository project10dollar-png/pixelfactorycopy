from pathlib import Path
from uuid import uuid4
import boto3
from botocore.config import Config
from .config import get_settings

def save_output(data: bytes, extension: str) -> str:
    settings = get_settings()
    key = f"pixel-factory/{uuid4().hex}.{extension}"
    if settings.r2_enabled:
        client = boto3.client(
            "s3",
            endpoint_url=settings.r2_endpoint_url,
            aws_access_key_id=settings.r2_access_key_id,
            aws_secret_access_key=settings.r2_secret_access_key,
            region_name="auto",
            config=Config(signature_version="s3v4"),
        )
        content_type = {"png":"image/png", "jpg":"image/jpeg", "webp":"image/webp"}[extension]
        client.put_object(Bucket=settings.r2_bucket, Key=key, Body=data, ContentType=content_type)
        if settings.r2_public_base_url:
            return f"{settings.r2_public_base_url.rstrip('/')}/{key}"
        return f"r2://{settings.r2_bucket}/{key}"
    path = Path(settings.output_dir) / key
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return f"/outputs/{key}"
