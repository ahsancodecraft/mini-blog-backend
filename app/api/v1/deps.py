from __future__ import annotations

from fastapi import Depends, Header
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db.models import UserModel
from app.db.session import get_db
from app.repositories.comment_repo import SqlAlchemyCommentRepository
from app.repositories.post_repo import SqlAlchemyPostRepository
from app.services.comment_service import CommentService
from app.services.errors import UnauthorizedError
from app.services.post_service import PostService
from app.services.slugger import HashSuffixSlugGenerator

bearer_scheme = HTTPBearer(auto_error=False)
slugger = HashSuffixSlugGenerator()


def get_post_service(db: Session = Depends(get_db)) -> PostService:
    return PostService(repo=SqlAlchemyPostRepository(db), slugger=slugger)


def get_comment_service(db: Session = Depends(get_db)) -> CommentService:
    return CommentService(
        comment_repo=SqlAlchemyCommentRepository(db),
        post_repo=SqlAlchemyPostRepository(db),
    )


def _extract_token(
    credentials: HTTPAuthorizationCredentials | None,
    authorization: str | None,
) -> str | None:
    if credentials and credentials.credentials:
        return credentials.credentials
    if authorization and authorization.lower().startswith("bearer "):
        return authorization.split(" ", 1)[1].strip()
    return None


def get_optional_user_id(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    authorization: str | None = Header(default=None),
) -> int | None:
    token = _extract_token(credentials, authorization)
    if not token:
        return None
    user_id = decode_access_token(token)
    if user_id is None:
        raise UnauthorizedError("Invalid or expired token")
    return user_id


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> UserModel:
    user_id = get_optional_user_id(credentials, authorization)
    if user_id is None:
        raise UnauthorizedError("Authentication required")
    user = db.get(UserModel, user_id)
    if user is None:
        raise UnauthorizedError("User not found")
    return user
