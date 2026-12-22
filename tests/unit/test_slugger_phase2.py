import re

from app.services.slugger import HashSuffixSlugGenerator, SlugGenerator, slugify_title


def test_slugify_basic_and_punctuation():
    assert slugify_title("  Intro to FastAPI!!  ") == "intro-to-fastapi"
    assert slugify_title("___") == "post"


def test_hash_suffix_slugger_handles_collision():
    slugger: SlugGenerator = HashSuffixSlugGenerator(suffix_length=6)
    existing = {"intro-to-fastapi"}

    slug = slugger.make_unique_slug("Intro to FastAPI", existing_slugs=existing)

    assert slug != "intro-to-fastapi"
    assert re.fullmatch(r"intro-to-fastapi-[0-9a-f]{6}", slug)


def test_hash_suffix_slugger_avoids_multiple_collisions():
    slugger = HashSuffixSlugGenerator(suffix_length=6)
    existing = {"hello-world", "hello-world-aaaaaa"}

    slug = slugger.make_unique_slug("Hello World", existing_slugs=existing)

    assert slug not in existing
    assert slug.startswith("hello-world-")
