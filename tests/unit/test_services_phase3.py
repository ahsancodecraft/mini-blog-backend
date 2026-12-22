import pytest

from app.domain.post import BlogPostEntity, CommentEntity, PostStatus
from app.services.comment_service import CommentService
from app.services.errors import BadRequestError, ForbiddenError, NotFoundError
from app.services.post_service import PostService
from app.services.slugger import HashSuffixSlugGenerator


class InMemoryPostRepo:
    def __init__(self) -> None:
        self.posts: dict[int, BlogPostEntity] = {}
        self._next_id = 1

    def get_by_id(self, post_id: int) -> BlogPostEntity | None:
        return self.posts.get(post_id)

    def get_by_slug(self, slug: str) -> BlogPostEntity | None:
        for post in self.posts.values():
            if post.slug == slug:
                return post
        return None

    def slug_exists(self, slug: str) -> bool:
        return self.get_by_slug(slug) is not None

    def save(self, post: BlogPostEntity) -> BlogPostEntity:
        if post.id is None:
            post.id = self._next_id
            self._next_id += 1
        self.posts[post.id] = post
        return post

    def list_published(
        self,
        *,
        limit: int = 20,
        offset: int = 0,
        tag: str | None = None,
        search: str | None = None,
    ) -> tuple[list[BlogPostEntity], int]:
        items = [p for p in self.posts.values() if p.status == "PUBLISHED"]
        if tag:
            items = [p for p in items if tag in p.tags]
        if search:
            q = search.lower()
            items = [p for p in items if q in p.title.lower() or q in p.content.lower()]
        total = len(items)
        return items[offset : offset + limit], total

    def list_drafts_by_author(
        self,
        author_id: int,
        *,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[BlogPostEntity], int]:
        items = [
            p for p in self.posts.values() if p.author_id == author_id and p.status == "DRAFT"
        ]
        return items[offset : offset + limit], len(items)

    def delete(self, post_id: int) -> None:
        self.posts.pop(post_id, None)


class InMemoryCommentRepo:
    def __init__(self) -> None:
        self.comments: dict[int, CommentEntity] = {}
        self._next_id = 1

    def get_by_id(self, comment_id: int) -> CommentEntity | None:
        return self.comments.get(comment_id)

    def list_by_post(self, post_id: int) -> list[CommentEntity]:
        return [c for c in self.comments.values() if c.post_id == post_id]

    def save(self, comment: CommentEntity) -> CommentEntity:
        if comment.comment_id is None:
            comment.comment_id = self._next_id
            self._next_id += 1
        self.comments[comment.comment_id] = comment
        return comment

    def delete(self, comment_id: int) -> None:
        self.comments.pop(comment_id, None)


def test_duplicate_titles_get_distinct_slugs_and_draft_hidden():
    post_repo = InMemoryPostRepo()
    service = PostService(post_repo, HashSuffixSlugGenerator())

    p1 = service.create_post(
        author_id=1,
        title="Intro to FastAPI",
        content="Draft body",
        status=PostStatus.DRAFT,
        tags=["Python"],
    )
    p2 = service.create_post(
        author_id=2,
        title="Intro to FastAPI",
        content="Published body",
        status=PostStatus.PUBLISHED,
        tags=["FastAPI"],
    )

    assert p1.slug != p2.slug
    feed, total = service.list_public_feed()
    assert total == 1
    assert feed[0].id == p2.id

    with pytest.raises(NotFoundError):
        service.get_post_by_slug(p1.slug, requester_id=2)

    assert service.get_post_by_slug(p1.slug, requester_id=1).id == p1.id


def test_comment_on_draft_rejected_and_dual_ownership_delete():
    post_repo = InMemoryPostRepo()
    comment_repo = InMemoryCommentRepo()
    post_service = PostService(post_repo, HashSuffixSlugGenerator())
    comment_service = CommentService(comment_repo, post_repo)

    draft = post_service.create_post(
        author_id=1, title="Draft", content="Body", status=PostStatus.DRAFT
    )
    with pytest.raises(BadRequestError):
        comment_service.create_comment(post_id=draft.id, author_id=2, body="Nice draft")

    post = post_service.create_post(
        author_id=1, title="Live", content="Body", status=PostStatus.PUBLISHED
    )
    comment = comment_service.create_comment(post_id=post.id, author_id=2, body="Great post")

    with pytest.raises(ForbiddenError):
        comment_service.delete_comment(comment.comment_id, requester_id=3)

    comment_service.delete_comment(comment.comment_id, requester_id=1)
    assert comment_repo.get_by_id(comment.comment_id) is None
