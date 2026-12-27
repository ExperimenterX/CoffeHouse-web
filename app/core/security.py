import secrets
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from app.core.config import settings

ALGORITHM = "HS256"


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    encoded = password.encode()
    # bcrypt only reads 72 bytes and newer releases raise beyond that.
    return len(encoded) <= 72 and bcrypt.checkpw(encoded, password_hash.encode())


# Compared against when the email is unknown, so timing does not reveal which emails exist.
DUMMY_HASH = hash_password(secrets.token_urlsafe(16))


def temporary_password() -> str:
    return secrets.token_urlsafe(12)


def create_token(account_id: int, token_version: int) -> str:
    # The payload is signed but readable, so it carries no personal data.
    now = datetime.now(timezone.utc)
    claims = {
        "sub": str(account_id),
        "ver": token_version,
        "iat": now,
        "exp": now + timedelta(minutes=settings.JWT_EXPIRE_MINUTES),
    }
    return jwt.encode(claims, settings.JWT_SECRET, algorithm=ALGORITHM)


def decode_token(token: str) -> dict:
    return jwt.decode(
        token, settings.JWT_SECRET, algorithms=[ALGORITHM], options={"require": ["sub", "ver", "exp"]}
    )
