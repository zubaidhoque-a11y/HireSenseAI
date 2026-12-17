from datetime import datetime, timedelta, timezone
from typing import Optional

import argon2
from jose import JWTError, jwt

from app.core.config import settings

verifier = argon2.PasswordHasher()


def hash_password(password: str) -> str:
    return verifier.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return verifier.verify(hashed_password, plain_password)
    except argon2.exceptions.VerifyMismatchError:
        return False


def create_access_token(subject: str, expires_delta: Optional[timedelta] = None) -> str:
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    to_encode = {"sub": str(subject), "exp": expire}
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm="HS256")
    return encoded_jwt


def decode_access_token(token: str) -> Optional[str]:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        subject: Optional[str] = payload.get("sub")
        return subject
    except JWTError:
        return None
