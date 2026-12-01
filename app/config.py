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
S3_ENDPOINT = env("S3_ENDPOINT", "")
S3_BUCKET = env("S3_BUCKET", "")

# При первом запуске: создать таблицы и засеять каталог (86 пород), если пусто.
AUTO_SEED = flag("AUTO_SEED", False)
