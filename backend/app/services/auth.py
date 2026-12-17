from typing import Optional
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.auth import Token, UserRegister


def register_user(db: Session, user_in: UserRegister) -> User:
    repo = UserRepository(db)
    existing = repo.get_by_email(user_in.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )
    user_data = {
        "full_name": user_in.full_name,
        "email": user_in.email,
        "hashed_password": hash_password(user_in.password),
        "role": user_in.role,
    }
    return repo.create(user_data)


def authenticate_user(db: Session, email: str, password: str) -> Optional[User]:
    repo = UserRepository(db)
    user = repo.get_by_email(email)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


def login_user(user: User) -> Token:
    access_token = create_access_token(subject=str(user.id))
    return Token(access_token=access_token)


def get_current_user(db: Session, user_id: UUID) -> Optional[User]:
    repo = UserRepository(db)
    return repo.get_by_id(user_id)
