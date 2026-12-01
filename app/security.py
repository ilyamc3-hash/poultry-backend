"""Демо-безопасность: sha256-хэш пароля и токен в памяти.

Перед продом заменить на bcrypt/argon2 и JWT (см. README).
"""

import hashlib
import secrets

# token -> teacher_id
_TOKENS: dict[str, str] = {}


def hash_password(password: str, salt: str | None = None) -> str:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.sha256(f"{salt}:{password}".encode()).hexdigest()
    return f"{salt}:{digest}"


def verify_password(password: str, stored: str) -> bool:
    try:
        salt, _ = stored.split(":", 1)
    except ValueError:
        return False
    return hash_password(password, salt) == stored


def issue_token(teacher_id: str) -> str:
    token = secrets.token_hex(24)
    _TOKENS[token] = teacher_id
    return token


def teacher_for(token: str) -> str | None:
    return _TOKENS.get(token)
