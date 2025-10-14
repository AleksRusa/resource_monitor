from datetime import datetime, timedelta, timezone

import jwt
from passlib.context import CryptContext
from django.conf import settings


pwd_context = CryptContext(schemes=["bcrypt"])


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_minutes: int) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=expires_minutes)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.AUTH_SECRET_KEY, algorithm="HS256")
    return encoded_jwt


def decode_token(token: str) -> str | None:
    payload = jwt.decode(
        token, settings.AUTH_SECRET_KEY, algorithms=["HS256"]
    )  # may raise
    return payload.get("sub")
