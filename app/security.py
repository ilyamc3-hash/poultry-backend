"""Безопасность: bcrypt-хэш паролей и JWT-токены доступа.

Пароли хэшируются bcrypt (соль хранится внутри хэша), токены — подписанные
JWT (HS256) с временем жизни. Секрет задаётся через `JWT_SECRET` (в проде
обязательно сменить дефолт).
"""

import time

import bcrypt
import jwt

from . import config


def hash_password(password: str) -> str:
    """Возвращает bcrypt-хэш пароля (соль встроена в хэш)."""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, stored: str) -> bool:
    """Проверяет пароль против bcrypt-хэша.

    Для невалидного/не-bcrypt хэша возвращает False (не падает).
    """
    if not stored or not stored.startswith(("$2a$", "$2b$", "$2y$")):
        return False
    try:
        return bcrypt.checkpw(password.encode("utf-8"), stored.encode("utf-8"))
    except ValueError:
        return False


def create_access_token(teacher_id: str) -> str:
    """Создаёт JWT access-токен с `sub` = teacher_id и сроком жизни из конфига."""
    now = int(time.time())
    payload = {
        "sub": teacher_id,
        "iat": now,
        "exp": now + config.JWT_ACCESS_TTL_SECONDS,
    }
    return jwt.encode(payload, config.JWT_SECRET, algorithm=config.JWT_ALGORITHM)


def decode_token(token: str) -> str | None:
    """Декодирует JWT и возвращает teacher_id (`sub`), либо None.

    Возвращает None при неверной подписи, истечении срока или иной ошибке.
    """
    try:
        payload = jwt.decode(
            token, config.JWT_SECRET, algorithms=[config.JWT_ALGORITHM]
        )
    except jwt.PyJWTError:
        return None
    sub = payload.get("sub")
    return sub if isinstance(sub, str) else None
