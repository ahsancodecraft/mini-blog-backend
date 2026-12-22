from __future__ import annotations

import logging

from app.domain.policies import ModerationPolicy
from app.domain.post import CommentEntity
from app.repositories.contracts import CommentRepository, PostRepository
from app.services.errors import BadRequestError, ForbiddenError, NotFoundError

logger = logging.getLogger(__name__)


class CommentService:
    def __init__(
        self,
        comment_repo: CommentRepository,
        post_repo: PostRepository,
    ) -> None:
        self.comment_repo = comment_repo
        self.post_repo = post_repo

    def create_comment(
        self,
        *,
        post_id: int,
        author_id: int,
        body: str,
    ) -> CommentEntity:
        post = self.post_repo.get_by_id(post_id)
        if post is None:
            raise NotFoundError("Post not found")

        if not post.accepts_comments():
            raise BadRequestError("Comments are only allowed on published posts")

        try:
            comment = CommentEntity(
                comment_id=None,
                post_id=post_id,
                author_id=author_id,
                body=body,
            )
        except ValueError as exc:
            raise BadRequestError(str(exc)) from exc

        return self.comment_repo.save(comment)

    def delete_comment(
        self,
        comment_id: int,
        *,
        requester_id: int,
    ) -> None:
        comment = self.comment_repo.get_by_id(comment_id)
        if comment is None:
            raise NotFoundError("Comment not found")

        post = self.post_repo.get_by_id(comment.post_id)
        if post is None:
            raise NotFoundError("Parent post not found")

        if not ModerationPolicy.can_delete_comment(
            comment_author_id=comment.author_id,
            post_author_id=post.author_id,
            requester_id=requester_id,
        ):
            raise ForbiddenError("Not authorized to delete this comment")

        self.comment_repo.delete(comment_id)
        logger.info(
            "comment_deleted comment_id=%s post_id=%s actor_id=%s",
            comment_id,
            comment.post_id,
            requester_id,
        )
