from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.db.models import UserModel
from app.db.session import get_db
from app.schemas.auth import TokenResponse, UserLoginRequest, UserRegisterRequest, UserResponse
from app.services.errors import ConflictError, UnauthorizedError

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(
    payload: UserRegisterRequest,
    db: Session = Depends(get_db),
) -> UserModel:
    email_key = payload.email.strip().lower()
    username_key = payload.username.strip()

    existing = db.scalar(
        select(UserModel).where(
            or_(UserModel.email == email_key, UserModel.username == username_key)
        )
    )
    if existing is not None:
        raise ConflictError("User with this email or username already exists")

    user = UserModel(
        username=username_key,
        email=email_key,
        password_hash=hash_password(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=TokenResponse, status_code=status.HTTP_200_OK)
def login_user(
    payload: UserLoginRequest,
    db: Session = Depends(get_db),
) -> TokenResponse:
    email_key = payload.email.strip().lower()
    user = db.scalar(select(UserModel).where(UserModel.email == email_key))
    if user is None or not verify_password(payload.password, user.password_hash):
        raise UnauthorizedError("Invalid credentials")

    token = create_access_token(user.id)
    return TokenResponse(access_token=token)
