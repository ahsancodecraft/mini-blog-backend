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


class FakeRepo:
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
        return items[offset : offset + limit], len(items)

    def list_drafts_by_author(self, author_id: int, *, limit: int = 20, offset: int = 0):
        items = [
            p for p in self.posts.values() if p.author_id == author_id and p.status == "DRAFT"
        ]
        return items[offset : offset + limit], len(items)

    def delete(self, post_id: int) -> None:
        self.posts.pop(post_id, None)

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


class FakeCommentRepoAdapter:
    def __init__(self, repo: FakeRepo) -> None:
        self.repo = repo

    def get_by_id(self, comment_id: int) -> CommentEntity | None:
        return self.repo.get_comment_by_id(comment_id)

    def list_by_post(self, post_id: int) -> list[CommentEntity]:
        return self.repo.list_by_post(post_id)

    def save(self, comment: CommentEntity) -> CommentEntity:
        return self.repo.save_comment(comment)

    def delete(self, comment_id: int) -> None:
        self.repo.delete_comment(comment_id)


def test_health_and_draft_isolation_and_comment_rules():
    repo = FakeRepo()
    post_service = PostService(repo=repo, slugger=HashSuffixSlugGenerator())
    comment_service = CommentService(comment_repo=FakeCommentRepoAdapter(repo), post_repo=repo)
    current_user = DummyUser(id=1, username="alice", email="alice@example.com")

    app.dependency_overrides[get_post_service] = lambda: post_service
    app.dependency_overrides[get_comment_service] = lambda: comment_service
    app.dependency_overrides[get_current_user] = lambda: current_user
    app.dependency_overrides[get_optional_user_id] = lambda: current_user.id

    try:
        client = TestClient(app)
        assert client.get("/health").status_code == 200

        draft_res = client.post(
            "/api/v1/posts",
            json={"title": "Draft Post", "content": "Secret", "status": "DRAFT", "tags": ["python"]},
        )
        assert draft_res.status_code == 201
        draft = draft_res.json()

        pub_res = client.post(
            "/api/v1/posts",
            json={"title": "Live Post", "content": "Public", "status": "PUBLISHED", "tags": ["fastapi"]},
        )
        assert pub_res.status_code == 201
        pub = pub_res.json()

        assert client.get(f"/api/v1/posts/{draft['slug']}").status_code == 200

        app.dependency_overrides[get_optional_user_id] = lambda: 2
        assert client.get(f"/api/v1/posts/{draft['slug']}").status_code == 404

        bad_comment = client.post(f"/api/v1/posts/{draft['id']}/comments", json={"body": "Draft comment"})
        assert bad_comment.status_code == 400

        ok_comment = client.post(f"/api/v1/posts/{pub['id']}/comments", json={"body": "Nice post"})
        assert ok_comment.status_code == 201
        cid = ok_comment.json()["id"]

        app.dependency_overrides[get_current_user] = lambda: DummyUser(id=3, username="charlie", email="c@example.com")
        assert client.delete(f"/api/v1/comments/{cid}").status_code == 403

        app.dependency_overrides[get_current_user] = lambda: current_user
        assert client.delete(f"/api/v1/comments/{cid}").status_code == 204
    finally:
        app.dependency_overrides.clear()
