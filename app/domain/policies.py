from __future__ import annotations

from app.domain.post import BlogPostEntity


class ModerationPolicy:
    @staticmethod
    def can_view_post(post: BlogPostEntity, requester_id: int | None) -> bool:
        if post.status == "PUBLISHED":
            return True
        if post.status == "DELETED":
            return False
        return requester_id is not None and requester_id == post.author_id

    @staticmethod
    def can_edit_post(post: BlogPostEntity, requester_id: int) -> bool:
        if post.status == "DELETED":
            return False
        return requester_id == post.author_id

    @staticmethod
    def can_delete_comment(
        comment_author_id: int,
        post_author_id: int,
        requester_id: int,
    ) -> bool:
        return requester_id in {comment_author_id, post_author_id}
