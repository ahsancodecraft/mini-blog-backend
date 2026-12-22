import re

import pytest

from app.domain.policies import ModerationPolicy
from app.domain.post import BlogPostEntity, CommentEntity, PostStatus
from app.services.slugger import HashSuffixSlugGenerator, slugify_title


def test_slugify_normalizes_text():
    assert slugify_title("Intro to FastAPI!") == "intro-to-fastapi"


def test_slugify_fallback_for_symbols():
    assert slugify_title("@@@") == "post"


def test_slug_collision_appends_hex_suffix():
    slugger = HashSuffixSlugGenerator(suffix_length=6)
    slug = slugger.make_unique_slug("Intro to FastAPI", existing_slugs={"intro-to-fastapi"})
    assert re.fullmatch(r"intro-to-fastapi-[0-9a-f]{6}", slug)


def test_slugger_rejects_short_suffix():
    with pytest.raises(ValueError):
        HashSuffixSlugGenerator(suffix_length=2)


def test_publish_sets_published_at_and_accepts_comments():
    post = BlogPostEntity(1, 10, "Title", "title", "Body")
    assert post.accepts_comments() is False
    post.publish(actor_id=10)
    assert post.status == "PUBLISHED"
    assert post.published_at is not None
    assert post.accepts_comments() is True


def test_publish_rejects_non_author():
    post = BlogPostEntity(1, 10, "Title", "title", "Body")
    with pytest.raises(PermissionError):
        post.publish(actor_id=99)


def test_moderation_policy_can_view_and_delete_comment():
    draft = BlogPostEntity(1, 10, "Draft", "draft", "Body", status=PostStatus.DRAFT)
    assert ModerationPolicy.can_view_post(draft, 10) is True
    assert ModerationPolicy.can_view_post(draft, 20) is False
    assert ModerationPolicy.can_view_post(draft, None) is False
    assert ModerationPolicy.can_delete_comment(20, 10, 20) is True
    assert ModerationPolicy.can_delete_comment(20, 10, 10) is True
    assert ModerationPolicy.can_delete_comment(20, 10, 30) is False


def test_comment_entity_rejects_blank():
    with pytest.raises(ValueError):
        CommentEntity(None, 1, 10, "   ")
