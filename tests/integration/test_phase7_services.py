import pytest

from app.domain.post import BlogPostEntity, CommentEntity, PostStatus
from app.services.comment_service import CommentService
from app.services.errors import BadRequestError, ForbiddenError, NotFoundError
from app.services.post_service import PostService
from app.services.slugger import HashSuffixSlugGenerator


class FakePostRepo:
    def __init__(self) -> None:
        self.posts: dict[int, BlogPostEntity] = {}
        self.comments: dict[int, CommentEntity] = {}
        self._post_id = 1
        self._comment_id = 1

    def get_by_id(self, post_id: int) -> BlogPostEntity | None:
        return self.posts.get(post_id)

    def get_by_slug(self, slug: str) -> BlogPostEntity | None:
        return next((p for p in self.posts.values() if p.slug == slug), None)

    def slug_exists(self, slug: str) -> bool:
        return self.get_by_slug(slug) is not None

    def save(self, post: BlogPostEntity) -> BlogPostEntity:
        if post.id is None:
            post.id = self._post_id
            self._post_id += 1
        self.posts[post.id] = post
        return post

    def list_published(self, *, limit: int = 20, offset: int = 0, tag=None, search=None):
        items = [p for p in self.posts.values() if p.status == "PUBLISHED"]
        if tag:
            items = [p for p in items if tag in p.tags]
        if search:
            q = search.lower()
            items = [p for p in items if q in p.title.lower() or q in p.content.lower()]
        return items[offset : offset + limit], len(items)

    def list_drafts_by_author(self, author_id: int, *, limit: int = 20, offset: int = 0):
        items = [
            p for p in self.posts.values() if p.author_id == author_id and p.status == "DRAFT"
        ]
        return items[offset : offset + limit], len(items)

    def delete(self, post_id: int) -> None:
        self.posts.pop(post_id, None)
        for cid in [k for k, v in self.comments.items() if v.post_id == post_id]:
            self.comments.pop(cid, None)


class FakeCommentRepo:
    def __init__(self, post_repo: FakePostRepo) -> None:
        self.post_repo = post_repo

    def get_by_id(self, comment_id: int) -> CommentEntity | None:
        return self.post_repo.comments.get(comment_id)

    def list_by_post(self, post_id: int) -> list[CommentEntity]:
        return [c for c in self.post_repo.comments.values() if c.post_id == post_id]

    def save(self, comment: CommentEntity) -> CommentEntity:
        if comment.comment_id is None:
            comment.comment_id = self.post_repo._comment_id
            self.post_repo._comment_id += 1
        self.post_repo.comments[comment.comment_id] = comment
        return comment

    def delete(self, comment_id: int) -> None:
        self.post_repo.comments.pop(comment_id, None)


def test_duplicate_titles_produce_distinct_slugs():
    repo = FakePostRepo()
    service = PostService(repo, HashSuffixSlugGenerator())
    p1 = service.create_post(author_id=1, title="Same Title", content="A", status=PostStatus.PUBLISHED)
    p2 = service.create_post(author_id=2, title="Same Title", content="B", status=PostStatus.PUBLISHED)
    assert p1.slug != p2.slug


def test_draft_post_not_visible_to_other_author():
    repo = FakePostRepo()
    service = PostService(repo, HashSuffixSlugGenerator())
    draft = service.create_post(author_id=1, title="Secret", content="WIP", status=PostStatus.DRAFT)
    with pytest.raises(NotFoundError):
        service.get_post_by_slug(draft.slug, requester_id=2)


def test_comment_on_draft_raises_bad_request():
    repo = FakePostRepo()
    post_svc = PostService(repo, HashSuffixSlugGenerator())
    comment_svc = CommentService(FakeCommentRepo(repo), repo)
    draft = post_svc.create_post(author_id=1, title="Draft", content="Body", status=PostStatus.DRAFT)
    with pytest.raises(BadRequestError):
        comment_svc.create_comment(post_id=draft.id, author_id=2, body="Hello")


def test_update_post_forbidden_for_non_author():
    repo = FakePostRepo()
    service = PostService(repo, HashSuffixSlugGenerator())
    post = service.create_post(author_id=1, title="Post", content="Body", status=PostStatus.DRAFT)
    with pytest.raises(ForbiddenError):
        service.update_post(post.id, actor_id=2, title="Hacked")


def test_delete_post_cascades_comments():
    repo = FakePostRepo()
    post_svc = PostService(repo, HashSuffixSlugGenerator())
    comment_svc = CommentService(FakeCommentRepo(repo), repo)
    post = post_svc.create_post(author_id=1, title="Live", content="Body", status=PostStatus.PUBLISHED)
    c = comment_svc.create_comment(post_id=post.id, author_id=2, body="Nice")
    post_svc.delete_post(post.id, actor_id=1)
    assert comment_svc.comment_repo.get_by_id(c.comment_id) is None


def test_list_drafts_returns_only_caller_drafts():
    repo = FakePostRepo()
    service = PostService(repo, HashSuffixSlugGenerator())
    service.create_post(author_id=1, title="A", content="X", status=PostStatus.DRAFT)
    service.create_post(author_id=2, title="B", content="Y", status=PostStatus.DRAFT)
    items, total = service.list_drafts_by_author(1)
    assert total == 1
    assert items[0].author_id == 1


def test_search_and_tag_filter_published_only():
    repo = FakePostRepo()
    service = PostService(repo, HashSuffixSlugGenerator())
    service.create_post(author_id=1, title="FastAPI Tips", content="Async", status=PostStatus.PUBLISHED, tags=["python"])
    service.create_post(author_id=1, title="FastAPI Draft", content="Async", status=PostStatus.DRAFT, tags=["python"])
    items, total = service.list_public_feed(tag="python", search="FastAPI")
    assert total == 1
    assert items[0].title == "FastAPI Tips"


def test_unpublish_blocks_new_comments():
    repo = FakePostRepo()
    post_svc = PostService(repo, HashSuffixSlugGenerator())
    comment_svc = CommentService(FakeCommentRepo(repo), repo)
    post = post_svc.create_post(author_id=1, title="Live", content="Body", status=PostStatus.PUBLISHED)
    post_svc.update_post(post.id, actor_id=1, status=PostStatus.DRAFT)
    with pytest.raises(BadRequestError):
        comment_svc.create_comment(post_id=post.id, author_id=2, body="Too late")
