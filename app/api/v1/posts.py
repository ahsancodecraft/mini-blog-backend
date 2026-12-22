from __future__ import annotations

from fastapi import APIRouter, Depends, Query, Response, status

from app.api.v1.deps import (
    get_comment_service,
    get_current_user,
    get_optional_user_id,
    get_post_service,
)
from app.db.models import UserModel
from app.schemas.comment import CommentCreateRequest, CommentResponse
from app.schemas.post import PostCreateRequest, PostListResponse, PostResponse, PostUpdateRequest
from app.services.comment_service import CommentService
from app.services.post_service import PostService

router = APIRouter(prefix="/posts", tags=["posts"])


def _to_post_response(post) -> PostResponse:
    return PostResponse(
        id=post.id,
        author_id=post.author_id,
        title=post.title,
        slug=post.slug,
        content=post.content,
        status=post.status,
        published_at=post.published_at,
        tags=post.tags,
    )


@router.post("", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
def create_post(
    payload: PostCreateRequest,
    current_user: UserModel = Depends(get_current_user),
    post_service: PostService = Depends(get_post_service),
) -> PostResponse:
    post = post_service.create_post(
        author_id=current_user.id,
        title=payload.title,
        content=payload.content,
        status=payload.status,
        tags=payload.tags,
    )
    return _to_post_response(post)


@router.get("", response_model=PostListResponse, status_code=status.HTTP_200_OK)
def list_public_posts(
    limit: int = Query(default=20, ge=1, le=50),
    offset: int = Query(default=0, ge=0),
    tag: str | None = Query(default=None),
    search: str | None = Query(default=None),
    post_service: PostService = Depends(get_post_service),
) -> PostListResponse:
    items, total = post_service.list_public_feed(
        limit=limit,
        offset=offset,
        tag=tag,
        search=search,
    )
    return PostListResponse(
        items=[_to_post_response(p) for p in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/me/drafts", response_model=PostListResponse, status_code=status.HTTP_200_OK)
def list_my_drafts(
    limit: int = Query(default=20, ge=1, le=50),
    offset: int = Query(default=0, ge=0),
    current_user: UserModel = Depends(get_current_user),
    post_service: PostService = Depends(get_post_service),
) -> PostListResponse:
    items, total = post_service.list_my_drafts(current_user.id, limit=limit, offset=offset)
    return PostListResponse(
        items=[_to_post_response(p) for p in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/{slug}", response_model=PostResponse, status_code=status.HTTP_200_OK)
def get_post_by_slug(
    slug: str,
    requester_id: int | None = Depends(get_optional_user_id),
    post_service: PostService = Depends(get_post_service),
) -> PostResponse:
    post = post_service.get_post_by_slug(slug, requester_id=requester_id)
    return _to_post_response(post)


@router.patch("/{post_id}", response_model=PostResponse, status_code=status.HTTP_200_OK)
def update_post(
    post_id: int,
    payload: PostUpdateRequest,
    current_user: UserModel = Depends(get_current_user),
    post_service: PostService = Depends(get_post_service),
) -> PostResponse:
    post = post_service.update_post(
        post_id,
        actor_id=current_user.id,
        title=payload.title,
        content=payload.content,
        status=payload.status,
        tags=payload.tags,
    )
    return _to_post_response(post)


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(
    post_id: int,
    current_user: UserModel = Depends(get_current_user),
    post_service: PostService = Depends(get_post_service),
) -> Response:
    post_service.delete_post(post_id, actor_id=current_user.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/{post_id}/comments",
    response_model=CommentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_comment(
    post_id: int,
    payload: CommentCreateRequest,
    current_user: UserModel = Depends(get_current_user),
    comment_service: CommentService = Depends(get_comment_service),
) -> CommentResponse:
    comment = comment_service.create_comment(
        post_id=post_id,
        author_id=current_user.id,
        body=payload.body,
    )
    return CommentResponse(
        id=comment.comment_id,
        post_id=comment.post_id,
        author_id=comment.author_id,
        body=comment.body,
        created_at=comment.created_at,
    )
