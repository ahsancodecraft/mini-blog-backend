from __future__ import annotations

from fastapi import APIRouter, Depends, Response, status

from app.api.v1.deps import get_comment_service, get_current_user
from app.db.models import UserModel
from app.services.comment_service import CommentService

router = APIRouter(prefix="/comments", tags=["comments"])


@router.delete("/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_comment(
    comment_id: int,
    current_user: UserModel = Depends(get_current_user),
    comment_service: CommentService = Depends(get_comment_service),
) -> Response:
    comment_service.delete_comment(comment_id, requester_id=current_user.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
