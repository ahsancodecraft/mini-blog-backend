from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from fastapi.testclient import TestClient

from app.api.v1.deps import (
    get_comment_service,
    get_current_user,
    get_optional_user_id,
    get_post_service,
)
from app.domain.post import BlogPostEntity, CommentEntity
from app.main import app
from app.services.comment_service import CommentService
from app.services.post_service import PostService
from app.services.slugger import HashSuffixSlugGenerator


@dataclass
class DummyUser:
    id: int
    username: str
    email: str


class ApiFakeRepo:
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

    def get_comment_by_id(self, comment_id: int) -> CommentEntity | None:
        return self.comments.get(comment_id)

    def list_by_post(self, post_id: int) -> list[CommentEntity]:
        return [c for c in self.comments.values() if c.post_id == post_id]

    def save_comment(self, comment: CommentEntity) -> CommentEntity:
        if comment.comment_id is None:
            comment.comment_id = self._comment_id
            self._comment_id += 1
            comment.created_at = datetime.now(timezone.utc)
        self.comments[comment.comment_id] = comment
        return comment

    def delete_comment(self, comment_id: int) -> None:
        self.comments.pop(comment_id, None)


class ApiFakeCommentRepo:
    def __init__(self, repo: ApiFakeRepo) -> None:
        self.repo = repo

    def get_by_id(self, comment_id: int) -> CommentEntity | None:
        return self.repo.get_comment_by_id(comment_id)

    def list_by_post(self, post_id: int) -> list[CommentEntity]:
        return self.repo.list_by_post(post_id)

    def save(self, comment: CommentEntity) -> CommentEntity:
        return self.repo.save_comment(comment)

    def delete(self, comment_id: int) -> None:
        self.repo.delete_comment(comment_id)


def _client_with_overrides(user_id: int = 1, repo: ApiFakeRepo | None = None):
    repo = repo or ApiFakeRepo()
    post_svc = PostService(repo=repo, slugger=HashSuffixSlugGenerator())
    comment_svc = CommentService(comment_repo=ApiFakeCommentRepo(repo), post_repo=repo)
    user = DummyUser(id=user_id, username=f"user{user_id}", email=f"u{user_id}@example.com")

    app.dependency_overrides[get_post_service] = lambda: post_svc
    app.dependency_overrides[get_comment_service] = lambda: comment_svc
    app.dependency_overrides[get_current_user] = lambda: user
    app.dependency_overrides[get_optional_user_id] = lambda: user_id
    return TestClient(app), repo


def test_health_endpoint():
    client, _ = _client_with_overrides()
    try:
        assert client.get("/health").status_code == 200
    finally:
        app.dependency_overrides.clear()


def test_create_published_and_draft_feed_isolation():
    client, _ = _client_with_overrides(1)
    try:
        r_draft = client.post("/api/v1/posts", json={"title": "D", "content": "C", "status": "DRAFT"})
        r_pub = client.post("/api/v1/posts", json={"title": "P", "content": "C", "status": "PUBLISHED"})
        assert r_draft.status_code == 201
        assert r_pub.status_code == 201
        feed = client.get("/api/v1/posts").json()
        assert feed["total"] == 1
        assert feed["items"][0]["status"] == "PUBLISHED"
    finally:
        app.dependency_overrides.clear()


def test_duplicate_title_posts_get_unique_slugs():
    client, _ = _client_with_overrides(1)
    try:
        r1 = client.post("/api/v1/posts", json={"title": "Same", "content": "C", "status": "PUBLISHED"})
        r2 = client.post("/api/v1/posts", json={"title": "Same", "content": "C", "status": "PUBLISHED"})
        assert r1.status_code == 201 and r2.status_code == 201
        assert r1.json()["slug"] != r2.json()["slug"]
    finally:
        app.dependency_overrides.clear()


def test_draft_slug_404_for_other_user_and_200_for_author():
    client, repo = _client_with_overrides(1)
    try:
        draft = client.post("/api/v1/posts", json={"title": "Priv", "content": "C", "status": "DRAFT"}).json()
        assert client.get(f"/api/v1/posts/{draft['slug']}").status_code == 200
        app.dependency_overrides[get_optional_user_id] = lambda: 2
        assert client.get(f"/api/v1/posts/{draft['slug']}").status_code == 404
    finally:
        app.dependency_overrides.clear()


def test_comment_on_draft_400_and_published_201():
    client, _ = _client_with_overrides(1)
    try:
        draft = client.post("/api/v1/posts", json={"title": "D", "content": "C", "status": "DRAFT"}).json()
        pub = client.post("/api/v1/posts", json={"title": "P", "content": "C", "status": "PUBLISHED"}).json()
        assert client.post(f"/api/v1/posts/{draft['id']}/comments", json={"body": "Hi"}).status_code == 400
        assert client.post(f"/api/v1/posts/{pub['id']}/comments", json={"body": "Hi"}).status_code == 201
    finally:
        app.dependency_overrides.clear()


def test_comment_validation_422_and_missing_post_404():
    client, _ = _client_with_overrides(1)
    try:
        assert client.post("/api/v1/posts/999/comments", json={"body": "Hi"}).status_code == 404
        assert client.post("/api/v1/posts/999/comments", json={"body": "   "}).status_code == 422
    finally:
        app.dependency_overrides.clear()


def test_comment_delete_dual_ownership_and_403():
    client, _ = _client_with_overrides(1)
    try:
        pub = client.post("/api/v1/posts", json={"title": "P", "content": "C", "status": "PUBLISHED"}).json()
        comment = client.post(f"/api/v1/posts/{pub['id']}/comments", json={"body": "Nice"}).json()
        app.dependency_overrides[get_current_user] = lambda: DummyUser(3, "u3", "u3@example.com")
        assert client.delete(f"/api/v1/comments/{comment['id']}").status_code == 403
        app.dependency_overrides[get_current_user] = lambda: DummyUser(1, "u1", "u1@example.com")
        assert client.delete(f"/api/v1/comments/{comment['id']}").status_code == 204
    finally:
        app.dependency_overrides.clear()


def test_pagination_limit_bounds_422():
    client, _ = _client_with_overrides(1)
    try:
        assert client.get("/api/v1/posts?limit=100").status_code == 422
        assert client.get("/api/v1/posts?limit=0").status_code == 422
    finally:
        app.dependency_overrides.clear()
