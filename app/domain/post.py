from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum


class PostStatus(str, Enum):
    DRAFT = "DRAFT"
    PUBLISHED = "PUBLISHED"
    DELETED = "DELETED"


@dataclass
class CommentEntity:
    comment_id: int | None
    post_id: int
    author_id: int
    body: str
    created_at: datetime | None = None

    def __post_init__(self) -> None:
        cleaned = self.body.strip()
        if not cleaned:
            raise ValueError("Comment body cannot be blank")
        self.body = cleaned


class BlogPostEntity:
    def __init__(
        self,
        post_id: int | None,
        author_id: int,
        title: str,
        slug: str,
        content: str,
        status: PostStatus | str = PostStatus.DRAFT,
        published_at: datetime | None = None,
        tags: list[str] | None = None,
    ) -> None:
        cleaned_title = title.strip()
        cleaned_content = content.strip()
        if not cleaned_title or not cleaned_content:
            raise ValueError("Post title and content are required")
        if not slug.strip():
            raise ValueError("Post slug is required")

        normalized_status = PostStatus(status)
        if normalized_status == PostStatus.PUBLISHED and published_at is None:
            published_at = datetime.now(timezone.utc)

        self.id = post_id
        self.author_id = author_id
        self.title = cleaned_title
        self.slug = slug.strip()
        self.content = cleaned_content
        self._status = normalized_status
        self.published_at = published_at
        self.tags: list[str] = list(
            dict.fromkeys(t.strip().lower() for t in (tags or []) if t.strip())
        )

    @property
    def status(self) -> str:
        return self._status.value

    def publish(self, actor_id: int) -> None:
        if actor_id != self.author_id:
            raise PermissionError("Only the post author can publish this article")
        if self._status == PostStatus.DELETED:
            raise ValueError("Cannot publish a deleted article")
        if self._status == PostStatus.DRAFT:
            self._status = PostStatus.PUBLISHED
            self.published_at = datetime.now(timezone.utc)

    def unpublish(self, actor_id: int) -> None:
        if actor_id != self.author_id:
            raise PermissionError("Only the post author can unpublish this article")
        if self._status == PostStatus.DELETED:
            raise ValueError("Cannot unpublish a deleted article")
        if self._status == PostStatus.PUBLISHED:
            self._status = PostStatus.DRAFT

    def mark_deleted(self, actor_id: int) -> None:
        if actor_id != self.author_id:
            raise PermissionError("Only the post author can delete this article")
        self._status = PostStatus.DELETED

    def accepts_comments(self) -> bool:
        return self._status == PostStatus.PUBLISHED
