from __future__ import annotations

from typing import Protocol

from app.domain.post import BlogPostEntity, CommentEntity


class PostRepository(Protocol):
    def get_by_id(self, post_id: int) -> BlogPostEntity | None: ...

    def get_by_slug(self, slug: str) -> BlogPostEntity | None: ...

    def slug_exists(self, slug: str) -> bool: ...

    def save(self, post: BlogPostEntity) -> BlogPostEntity: ...

    def list_published(
        self,
        *,
        limit: int = 20,
        offset: int = 0,
        tag: str | None = None,
        search: str | None = None,
    ) -> tuple[list[BlogPostEntity], int]: ...

    def list_drafts_by_author(
        self,
        author_id: int,
        *,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[BlogPostEntity], int]: ...

    def delete(self, post_id: int) -> None: ...


class CommentRepository(Protocol):
    def get_by_id(self, comment_id: int) -> CommentEntity | None: ...

    def list_by_post(self, post_id: int) -> list[CommentEntity]: ...

    def save(self, comment: CommentEntity) -> CommentEntity: ...

    def delete(self, comment_id: int) -> None: ...
