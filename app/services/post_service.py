from __future__ import annotations

import logging
from typing import Callable

from app.domain.policies import ModerationPolicy
from app.domain.post import BlogPostEntity, PostStatus
from app.repositories.contracts import PostRepository
from app.services.errors import BadRequestError, ForbiddenError, NotFoundError
from app.services.slugger import SlugGenerator

logger = logging.getLogger(__name__)


class PostService:
    def __init__(
        self,
        repo: PostRepository,
        slugger: SlugGenerator,
        slug_lookup: Callable[[str], set[str]] | None = None,
    ) -> None:
        self.repo = repo
        self.slugger = slugger
        self._slug_lookup = slug_lookup

    def _existing_slugs(self, base_title: str) -> set[str]:
        if self._slug_lookup is not None:
            return self._slug_lookup(base_title)
        return set()

    def create_post(
        self,
        *,
        author_id: int,
        title: str,
        content: str,
        status: PostStatus | str = PostStatus.DRAFT,
        tags: list[str] | None = None,
    ) -> BlogPostEntity:
        normalized_status = PostStatus(status)
        if normalized_status == PostStatus.DELETED:
            raise BadRequestError("Cannot create a post directly in DELETED state")

        existing = self._existing_slugs(title)
        slug = self.slugger.make_unique_slug(title, existing_slugs=existing)
        if self.repo.slug_exists(slug):
            existing.add(slug)
            slug = self.slugger.make_unique_slug(title, existing_slugs=existing)

        post = BlogPostEntity(
            post_id=None,
            author_id=author_id,
            title=title,
            slug=slug,
            content=content,
            status=normalized_status,
            tags=tags,
        )
        saved = self.repo.save(post)
        if saved.status == PostStatus.PUBLISHED.value:
            logger.info(
                "post_published post_id=%s actor_id=%s slug=%s",
                saved.id,
                author_id,
                saved.slug,
            )
        return saved

    def get_post_by_slug(
        self,
        slug: str,
        *,
        requester_id: int | None = None,
    ) -> BlogPostEntity:
        post = self.repo.get_by_slug(slug)
        if post is None:
            raise NotFoundError("Post not found")
        if not ModerationPolicy.can_view_post(post, requester_id):
            raise NotFoundError("Post not found")
        return post

    def list_public_feed(
        self,
        *,
        limit: int = 20,
        offset: int = 0,
        tag: str | None = None,
        search: str | None = None,
    ) -> tuple[list[BlogPostEntity], int]:
        normalized_tag = tag.strip().lower() if tag and tag.strip() else None
        normalized_search = search.strip() if search and search.strip() else None
        return self.repo.list_published(
            limit=limit,
            offset=offset,
            tag=normalized_tag,
            search=normalized_search,
        )

    def list_my_drafts(
        self,
        author_id: int,
        *,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[BlogPostEntity], int]:
        return self.repo.list_drafts_by_author(author_id, limit=limit, offset=offset)

    def list_drafts_by_author(
        self,
        author_id: int,
        *,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[BlogPostEntity], int]:
        return self.repo.list_drafts_by_author(author_id, limit=limit, offset=offset)

    def update_post(
        self,
        post_id: int,
        *,
        actor_id: int,
        title: str | None = None,
        content: str | None = None,
        status: PostStatus | str | None = None,
        tags: list[str] | None = None,
    ) -> BlogPostEntity:
        post = self.repo.get_by_id(post_id)
        if post is None or post.status == PostStatus.DELETED.value:
            raise NotFoundError("Post not found")

        if not ModerationPolicy.can_edit_post(post, actor_id):
            raise ForbiddenError("Only the post author can edit this post")

        if title is not None:
            cleaned_title = title.strip()
            if not cleaned_title:
                raise BadRequestError("Post title cannot be blank")
            post.title = cleaned_title

        if content is not None:
            cleaned_content = content.strip()
            if not cleaned_content:
                raise BadRequestError("Post content cannot be blank")
            post.content = cleaned_content

        if tags is not None:
            post.tags = list(dict.fromkeys(t.strip().lower() for t in tags if t.strip()))

        previous_status = post.status
        if status is not None:
            target_status = PostStatus(status)
            if target_status == PostStatus.PUBLISHED and post.status != PostStatus.PUBLISHED.value:
                post.publish(actor_id)
            elif target_status == PostStatus.DRAFT and post.status != PostStatus.DRAFT.value:
                post.unpublish(actor_id)
            elif target_status == PostStatus.DELETED:
                raise BadRequestError("Use DELETE endpoint to delete a post")

        saved = self.repo.save(post)
        if previous_status != PostStatus.PUBLISHED.value and saved.status == PostStatus.PUBLISHED.value:
            logger.info(
                "post_published post_id=%s actor_id=%s slug=%s",
                saved.id,
                actor_id,
                saved.slug,
            )
        return saved

    def delete_post(self, post_id: int, *, actor_id: int) -> None:
        post = self.repo.get_by_id(post_id)
        if post is None or post.status == PostStatus.DELETED.value:
            raise NotFoundError("Post not found")

        if post.author_id != actor_id:
            raise ForbiddenError("Only the post author can delete this post")

        self.repo.delete(post_id)
