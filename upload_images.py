"""CLI: загрузка 86 иллюстраций пород в S3 (Timeweb S3).

Запуск (локально, из каталога backend):
    S3_ENDPOINT=... S3_BUCKET=... S3_ACCESS_KEY=... S3_SECRET_KEY=... \
      python -m upload_images

Изображения берутся из `poultry_app/assets/images/breeds/*.png` (рядом с backend).
Переопределить каталог: IMAGES_DIR=/abs/path.

Идемпотентен: повторная загрузка перезаписывает объект по ключу breeds/<id>.png.
По завершении пишет `s3_mapping.json` (id породы -> публичный URL) для
последующего обновления `image_url` в каталоге.
"""
import glob
import json
import os
import sys

from app import s3

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_IMAGES_DIR = os.path.join(PROJECT_ROOT, "poultry_app", "assets", "images", "breeds")


def main() -> None:
    images_dir = os.environ.get("IMAGES_DIR", DEFAULT_IMAGES_DIR)
    if not os.path.isdir(images_dir):
        raise SystemExit(f"Каталог изображений не найден: {images_dir}")

    if not s3.configured():
        raise SystemExit(
            "S3 не настроен: задайте S3_ENDPOINT, S3_BUCKET, S3_ACCESS_KEY, S3_SECRET_KEY"
        )

    files = sorted(glob.glob(os.path.join(images_dir, "*.png")))
    if not files:
        raise SystemExit(f"В каталоге нет PNG: {images_dir}")

    mapping: dict[str, str] = {}
    for i, path in enumerate(files, 1):
        filename = os.path.basename(path)
        breed_id = filename[:-4]  # без .png
        key = f"breeds/{filename}"
        url = s3.upload_file(path, key)
        mapping[breed_id] = url
        print(f"[{i}/{len(files)}] {filename} -> {key}")

    out = os.path.join(PROJECT_ROOT, "backend", "s3_mapping.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(mapping, f, ensure_ascii=False, indent=2)
    print(f"\nЗагружено: {len(files)} изображений")
    print(f"Маппинг id -> URL: {out}")


if __name__ == "__main__":
    sys.exit(main())
