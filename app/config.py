import os


def env(name: str, default: str = "") -> str:
    return os.getenv(name, default)


def flag(name: str, default: bool = False) -> bool:
    value = env(name, "true" if default else "false")
    return value.strip().lower() in {"1", "true", "yes", "on"}


DATABASE_URL = env(
    "DATABASE_URL",
    "postgresql+psycopg2://poultry:poultry@localhost:5432/poultry",
)
ADMIN_KEY = env("ADMIN_KEY", "dev-admin-key")
# Секрет подписи JWT-токенов преподавателя. Обязательно сменить в проде:
#   openssl rand -hex 32
# (для HS256 ключ должен быть не короче 32 байт).
JWT_SECRET = env("JWT_SECRET", "dev-jwt-secret-change-me-0123456789abcdef")
JWT_ALGORITHM = env("JWT_ALGORITHM", "HS256")
# Время жизни access-токена (сек). По умолчанию 7 суток.
JWT_ACCESS_TTL_SECONDS = int(
    env("JWT_ACCESS_TTL_SECONDS", str(7 * 24 * 60 * 60))
)
S3_ENDPOINT = env("S3_ENDPOINT", "")
S3_BUCKET = env("S3_BUCKET", "")
S3_ACCESS_KEY = env("S3_ACCESS_KEY", "")
S3_SECRET_KEY = env("S3_SECRET_KEY", "")
S3_REGION = env("S3_REGION", "ru-1")
# Публичный/CDN-префикс URL изображений, если отличается от endpoint/bucket
# (например, https://cdn.example.ru). Если пусто — собирается из endpoint+bucket.
S3_PUBLIC_BASE = env("S3_PUBLIC_BASE", "")

# При первом запуске: создать таблицы и засеять каталог (86 пород), если пусто.
AUTO_SEED = flag("AUTO_SEED", False)
