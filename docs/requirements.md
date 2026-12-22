# Requirements Note — Mini Blog & Content Publishing REST API (Capstone 05)

**Repository:** `ahsancodecraft/mini-blog-backend`  
**Stack:** FastAPI, SQLAlchemy 2.0, PostgreSQL 16 (`psycopg`), Alembic, PyJWT, Bcrypt, Docker, GitHub Actions, Render  
**Live Deployment:** `https://mini-blog-api-k1qf.onrender.com`

---

## 1. Draft & Publish Lifecycle Rules

- **Initial State:** Newly authored posts default to `DRAFT` unless explicitly created as `PUBLISHED`. Direct creation in `DELETED` state is rejected (`400`).
- **Draft Isolation:** `DRAFT` posts are excluded from the public feed (`GET /api/v1/posts`) and from unauthenticated or non-author lookups (`GET /api/v1/posts/{slug}` returns `404` so existence is not leaked). Only the author can view their own drafts via `GET /api/v1/posts/me/drafts`.
- **Publishing & Unpublishing:** Only the post owner can transition a post between `DRAFT` and `PUBLISHED` via `PATCH /api/v1/posts/{post_id}`. Publishing sets `published_at` once (preserving the original timestamp on subsequent edits); unpublishing clears public visibility without losing content.
- **Deletion & Cascades:** `DELETE /api/v1/posts/{post_id}` is restricted to the author (`403` for other authenticated users) and cascades to remove associated rows in `comments` and `post_tags`.

---

## 2. Slug Uniqueness & Collision Handling

- **Normalization:** Titles are lowercased, stripped of non-alphanumeric runs into hyphens, and collapsed to a deterministic base slug (falling back to `post` if empty).
- **Collision-Safe Generation:** `HashSuffixSlugGenerator` implements the `SlugGenerator` contract. When a base slug already exists, it appends a short SHA-256 hex suffix (e.g., `intro-to-fastapi-a1b2c3`) and re-checks persistence before saving.
- **Database Enforcement:** A `UNIQUE` constraint on `posts.slug` acts as the final concurrency guard against race conditions alongside a composite index on `(status, published_at)` for feed queries.

---

## 3. Comment Moderation & Ownership Policies

- **Published-Only Gate:** Comments (`POST /api/v1/posts/{post_id}/comments`) are permitted only on `PUBLISHED` posts. Attempting to comment on a `DRAFT` returns `400`; missing posts return `404`.
- **Dual-Ownership Deletion:** `DELETE /api/v1/comments/{comment_id}` succeeds (`204`) if the caller is **either** the comment author **or** the parent post's author. Any other authenticated user receives `403`, and unauthenticated callers receive `401`.
- **Non-Blank Validation:** Empty or whitespace-only comment bodies are rejected before persistence (`422` / `400`).

---

## 4. Consistent Error & Auth Contracts

| Status | Meaning in This API |
| :--- | :--- |
| `400` | Invalid state transition (e.g., commenting on a draft, invalid `DELETED` create) |
| `401` | Missing, expired, or invalid JWT bearer token |
| `403` | Authenticated caller lacks post or comment moderation ownership |
| `404` | Resource missing or hidden draft queried by a non-author |
| `409` | Duplicate `username`, `email`, or normalized `tag` name |
| `422` | Schema or query-bound validation failure (e.g., `limit` outside `1..50`) |
