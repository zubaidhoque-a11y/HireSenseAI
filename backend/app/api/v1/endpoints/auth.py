from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.auth import Token, UserLogin, UserRegister
from app.services.auth import authenticate_user, login_user, register_user

router = APIRouter()


@router.post(
    "/register",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
)
def register(
    user_in: UserRegister,
    db: Annotated[Session, Depends(get_db)],
) -> dict:
    user = register_user(db, user_in)
    return {
        "id": str(user.id),
        "email": user.email,
        "role": user.role,
        "message": "User registered successfully",
    }


@router.post("/login", response_model=Token, summary="Login and receive access token")
def login(
    user_in: UserLogin,
    db: Annotated[Session, Depends(get_db)],
) -> Token:
    user = authenticate_user(db, user_in.email, user_in.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return login_user(user)


@router.get("/me", response_model=dict, summary="Get current authenticated user")
def get_me(
    current_user: Annotated[User, Depends(get_current_user)],
) -> dict:
    return {
        "id": str(current_user.id),
        "full_name": current_user.full_name,
        "email": current_user.email,
        "role": current_user.role,
        "is_active": current_user.is_active,
    }
