import pytest

from app.domain import BlogPostEntity, CommentEntity, ModerationPolicy, PostStatus


def test_draft_post_hidden_from_other_users():
    post = BlogPostEntity(
        post_id=1,
        author_id=10,
        title="Secret Draft",
        slug="secret-draft",
        content="WIP",
    )
    assert post.status == "DRAFT"
    assert post.accepts_comments() is False
    assert ModerationPolicy.can_view_post(post, requester_id=10) is True
    assert ModerationPolicy.can_view_post(post, requester_id=99) is False
    assert ModerationPolicy.can_view_post(post, requester_id=None) is False


def test_publish_transitions_and_comments_allowed():
    post = BlogPostEntity(
        post_id=2,
        author_id=10,
        title="FastAPI Guide",
        slug="fastapi-guide",
        content="Body",
        tags=["Python", "fastapi", "python"],
    )
    assert post.tags == ["python", "fastapi"]

    with pytest.raises(PermissionError):
        post.publish(actor_id=99)

    post.publish(actor_id=10)
    assert post.status == "PUBLISHED"
    assert post.published_at is not None
    assert post.accepts_comments() is True

    post.unpublish(actor_id=10)
    assert post.status == "DRAFT"
    assert post.accepts_comments() is False


def test_dual_ownership_comment_deletion():
    assert ModerationPolicy.can_delete_comment(1, 2, 1) is True
    assert ModerationPolicy.can_delete_comment(1, 2, 2) is True
    assert ModerationPolicy.can_delete_comment(1, 2, 3) is False


def test_reject_blank_title_or_comment():
    with pytest.raises(ValueError):
        BlogPostEntity(None, 10, "   ", "slug", "Content")

    with pytest.raises(ValueError):
        CommentEntity(None, 1, 10, "   ")


def test_deleted_post_is_terminal():
    post = BlogPostEntity(3, 10, "Post", "post", "Body", status=PostStatus.PUBLISHED)
    post.mark_deleted(actor_id=10)
    assert post.status == "DELETED"
    assert post.accepts_comments() is False
    assert ModerationPolicy.can_view_post(post, requester_id=10) is False
    assert ModerationPolicy.can_edit_post(post, requester_id=10) is False
