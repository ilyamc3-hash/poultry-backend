"""S3-совместимое хранилище (Timeweb S3) для иллюстраций пород.

Публичное хранилище медиа: изображения пород загружаются в бакет и отдаются
через CDN. Настройки — `S3_ENDPOINT`, `S3_BUCKET`, `S3_ACCESS_KEY`,
`S3_SECRET_KEY`, `S3_REGION`, `S3_PUBLIC_BASE` (см. config.py).
"""
from __future__ import annotations

from . import config


def configured() -> bool:
    """Готово ли хранилище к работе (заданы endpoint, bucket и ключи)."""
    return bool(
        config.S3_ENDPOINT
        and config.S3_BUCKET
        and config.S3_ACCESS_KEY
        and config.S3_SECRET_KEY
    )


def client():
    """Возвращает boto3-клиент S3 (ленивый импорт, чтобы не тянуть boto3 в рантайм)."""
    import boto3

    return boto3.client(
        "s3",
        endpoint_url=config.S3_ENDPOINT,
        aws_access_key_id=config.S3_ACCESS_KEY,
        aws_secret_access_key=config.S3_SECRET_KEY,
        region_name=config.S3_REGION or None,
    )


def upload_file(path: str, key: str, content_type: str = "image/png") -> str:
    """Загружает файл в бакет и возвращает публичный URL."""
    c = client()
    c.upload_file(
        path,
        config.S3_BUCKET,
        key,
        ExtraArgs={"ContentType": content_type, "ACL": "public-read"},
    )
    return public_url(key)


def public_url(key: str) -> str:
    """Публичный URL объекта по ключу."""
    base = (config.S3_PUBLIC_BASE or "").rstrip("/")
    if base:
        return f"{base}/{key}"
    endpoint = config.S3_ENDPOINT.rstrip("/")
    return f"{endpoint}/{config.S3_BUCKET}/{key}"
