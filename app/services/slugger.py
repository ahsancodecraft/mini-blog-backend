from __future__ import annotations

import re
import secrets
from typing import Protocol


class SlugGenerator(Protocol):
    def make_unique_slug(
        self,
        title: str,
        existing_slugs: set[str] | None = None,
    ) -> str: ...


def slugify_title(title: str) -> str:
    normalized = title.strip().lower()
    slug = re.sub(r"[^a-z0-9]+", "-", normalized)
    slug = slug.strip("-")
    return slug or "post"


class HashSuffixSlugGenerator:
    """Generates URL-safe slugs and appends a short hex suffix on collisions."""

    def __init__(self, suffix_length: int = 6) -> None:
        if suffix_length < 4:
            raise ValueError("suffix_length must be at least 4")
        self.suffix_length = suffix_length

    def make_unique_slug(
        self,
        title: str,
        existing_slugs: set[str] | None = None,
    ) -> str:
        base = slugify_title(title)
        taken = existing_slugs or set()

        if base not in taken:
            return base

        for _ in range(25):
            suffix = secrets.token_hex((self.suffix_length + 1) // 2)[: self.suffix_length]
            candidate = f"{base}-{suffix}"
            if candidate not in taken:
                return candidate

        raise RuntimeError("Unable to generate a unique slug after retries")
