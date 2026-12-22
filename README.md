<div align="center">

# Mini Blog & Content Publishing REST API

<p>
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.12" />
  <img src="https://img.shields.io/badge/FastAPI-0.115+-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/PostgreSQL-16-4169E1?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL 16" />
  <img src="https://img.shields.io/badge/SQLAlchemy-2.0-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white" alt="SQLAlchemy 2.0" />
  <img src="https://img.shields.io/badge/Alembic-Migrations-6BA539?style=for-the-badge&logo=alembic&logoColor=white" alt="Alembic" />
  <img src="https://img.shields.io/badge/Pytest-37_Passed-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white" alt="Pytest" />
  <img src="https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker" />
  <img src="https://img.shields.io/badge/GitHub_Actions-CI-2088FF?style=for-the-badge&logo=githubactions&logoColor=white" alt="GitHub Actions" />
  <img src="https://img.shields.io/badge/Render-Live_Verified-46E3B7?style=for-the-badge&logo=render&logoColor=black" alt="Render" />
  <img src="https://img.shields.io/badge/Auth-JWT_&_Bcrypt-000000?style=for-the-badge&logo=jsonwebtokens&logoColor=white" alt="JWT & Bcrypt" />
</p>

**Capstone Project 05** — Production-grade Mini Blog & Content Publishing REST API built with **FastAPI**, **SQLAlchemy 2.0**, **PostgreSQL**, **Alembic**, **Bcrypt/PyJWT**, and **Docker**. Enforces strict domain-driven boundaries, collision-safe slugging, draft/published lifecycle isolation, tag filtering, and dual-ownership comment moderation.

</div>

---

## Live Verification & Proof

- **Repository:** `https://github.com/ahsancodecraft/mini-blog-backend`
- **Cloud Deployment (Render):** Live and verified (`GET /health` -> `200`, Swagger UI available at `/docs`)
  - Health URL: `https://mini-blog-api-k1qf.onrender.com/health`
  - Docs URL: `https://mini-blog-api-k1qf.onrender.com/docs`
- **Postman Collection:** `postman_collection.json` (v2.1 importable suite with auto-saved `token`, `post_id`, `post_slug`, `comment_id`, and `tag_id` variables targeting `https://mini-blog-api-k1qf.onrender.com`)
- **Automated Test Suite:** `37 passed` (`pytest -v` across `unit/`, `integration/`, and `api/` covering domain policies, slugger collisions, service orchestration, and API status matrix)

---

## Tech Stack

| Layer | Stack | Logo |
| :--- | :--- | :---: |
| **Language** | Python 3.12 | <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/python/python-original.svg" width="28" alt="Python" /> |
| **Framework** | FastAPI + Uvicorn | <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/fastapi/fastapi-original.svg" width="28" alt="FastAPI" /> |
| **Database** | PostgreSQL 16 (`psycopg` v3) | <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/postgresql/postgresql-original.svg" width="28" alt="PostgreSQL" /> |
| **ORM & Migrations** | SQLAlchemy 2.0 & Alembic | <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/sqlalchemy/sqlalchemy-original.svg" width="28" alt="SQLAlchemy" /> |
| **Auth & Security** | PyJWT (`HS256`) & Bcrypt | <img src="https://img.shields.io/badge/JWT-Bcrypt-black?logo=jsonwebtokens&logoColor=white" alt="JWT" /> |
| **Testing & CI** | Pytest & GitHub Actions | <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/pytest/pytest-original.svg" width="28" alt="Pytest" /> |
| **Containers** | Docker & Docker Compose | <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/docker/docker-original.svg" width="28" alt="Docker" /> |
| **Cloud Hosting** | Render (Postgres + Docker Web Service) | <img src="https://img.shields.io/badge/Render-46E3B7?logo=render&logoColor=black" alt="Render" /> |

---

## Directory Tree

```text
mini_blog_backend/
├── .github/workflows/ci.yml
├── alembic/
│   ├── env.py
│   └── versions/0001_initial_schema.py
├── app/
│   ├── api/v1/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── comments.py
│   │   ├── deps.py
│   │   ├── posts.py
│   │   └── tags.py
│   ├── core/
│   │   ├── config.py
│   │   └── security.py
│   ├── db/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   └── session.py
│   ├── domain/
│   │   ├── policies.py
│   │   └── post.py
│   ├── repositories/
│   │   ├── __init__.py
│   │   ├── comment_repo.py
│   │   ├── contracts.py
│   │   └── post_repo.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── comment.py
│   │   └── post.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── comment_service.py
│   │   ├── errors.py
│   │   ├── post_service.py
│   │   └── slugger.py
│   └── main.py
├── tests/
│   ├── api/
│   ├── integration/
│   └── unit/
├── .dockerignore
├── .gitignore
├── alembic.ini
├── docker-compose.yml
├── Dockerfile
├── postman_collection.json
├── pytest.ini
├── render.yaml
├── requirements.txt
└── README.md
```

---

## Database Schema & ER Diagram

```mermaid
erDiagram
    USERS ||--o{ POSTS : writes
    USERS ||--o{ COMMENTS : authors
    POSTS ||--o{ COMMENTS : has
    POSTS ||--o{ POST_TAGS : tagged_with
    TAGS ||--o{ POST_TAGS : categorizes

    USERS {
        int id PK
        string username UK
        string email UK
        string password_hash
        timestamptz created_at
    }
    POSTS {
        int id PK
        int author_id FK
        string title
        string slug UK
        text content
        string status
        timestamptz published_at
        timestamptz created_at
    }
    TAGS {
        int id PK
        string name UK
    }
    POST_TAGS {
        int post_id PK,FK
        int tag_id PK,FK
    }
    COMMENTS {
        int id PK
        int post_id FK
        int author_id FK
        text body
        timestamptz created_at
    }
```

| Table | Primary Key | Constraints / Foreign Keys | Indexes |
| :--- | :--- | :--- | :--- |
| `users` | `id` | `UNIQUE(username)`, `UNIQUE(email)` | — |
| `posts` | `id` | `author_id -> users.id (CASCADE)`, `UNIQUE(slug)` | `ix_posts_status_published_at` |
| `tags` | `id` | `UNIQUE(name)` | — |
| `post_tags` | `(post_id, tag_id)` | `post_id -> posts.id (CASCADE)`, `tag_id -> tags.id (CASCADE)` | Composite PK |
| `comments` | `id` | `post_id -> posts.id (CASCADE)`, `author_id -> users.id (CASCADE)` | — |

---

## API Endpoints

| Method | Path | Auth | Purpose | Status Codes |
| :--- | :--- | :---: | :--- | :--- |
| `GET` | `/health` | No | Health check | `200` |
| `POST` | `/api/v1/auth/register` | No | Register user | `201`, `409`, `422` |
| `POST` | `/api/v1/auth/login` | No | Login & issue JWT | `200`, `401`, `422` |
| `POST` | `/api/v1/posts` | Bearer | Create `DRAFT` / `PUBLISHED` post | `201`, `401`, `422` |
| `GET` | `/api/v1/posts` | No | Public feed (`limit` 1–50, `offset`, `tag`, `search`) | `200`, `422` |
| `GET` | `/api/v1/posts/me/drafts` | Bearer | Caller's drafts | `200`, `401` |
| `GET` | `/api/v1/posts/{slug}` | Optional | Read post (`404` on other users' drafts) | `200`, `401`, `404` |
| `PATCH` | `/api/v1/posts/{post_id}` | Bearer | Edit or toggle post status | `200`, `400`, `403`, `404` |
| `DELETE` | `/api/v1/posts/{post_id}` | Bearer | Delete post (cascades comments) | `204`, `403`, `404` |
| `POST` | `/api/v1/posts/{post_id}/comments` | Bearer | Comment on `PUBLISHED` post | `201`, `400`, `401`, `404`, `422` |
| `DELETE` | `/api/v1/comments/{comment_id}` | Bearer | Delete comment (comment/post author) | `204`, `401`, `403`, `404` |
| `GET` | `/api/v1/tags` | No | List tags | `200` |
| `POST` | `/api/v1/tags` | Bearer | Create tag | `201`, `401`, `409`, `422` |

---

## Postman API Testing

1. Import `postman_collection.json` into Postman (`base_url` is set to `https://mini-blog-api-k1qf.onrender.com`).
2. Run **Health Check** (`200`) -> **Auth - Register** (`201`/`409`) -> **Auth - Login (Save Token)** (`200`, stores `token`).
3. Run **Tags - Create** (`201`) -> **Posts - Create Draft** (`201`, stores `post_id` & `post_slug`) -> **Posts - My Drafts** (`200`).
4. Verify draft isolation by requesting `GET /api/v1/posts/{{post_slug}}` as an unauthenticated or non-author client (`404`).
5. Run **Posts - Publish** (`200`) -> **Posts - Public Feed** (`200`) -> **Comments - Create** (`201`) -> **Comments - Delete** (`204`) -> **Posts - Delete** (`204`).

---

## Local Setup, Repo Hygiene, Docker & Render

```powershell
# 1. Repo hygiene: keep .env untracked, remove stray requirement.txt & caches
if (Test-Path .\requirement.txt) { Remove-Item .\requirement.txt -Force }
git rm --cached .env 2>$null
Get-ChildItem -Recurse -Directory -Filter "__pycache__" | Remove-Item -Recurse -Force

# 2. Generate JWT secret & install deps
python -c "import secrets; print(secrets.token_hex(32))"
pip install -r requirements.txt

# 3. Apply migrations & run test suite
alembic upgrade head
python -m pytest -v

# 4. Free port 8000 if occupied & start Docker Compose stack
$ids = docker ps -q --filter "publish=8000"; if ($ids) { docker stop $ids; docker rm $ids }
docker compose down --remove-orphans
docker compose up --build -d

# 5. Verify live Render deployment
Invoke-RestMethod "[https://mini-blog-api-k1qf.onrender.com/health](https://mini-blog-api-k1qf.onrender.com/health)"
```

---

## 5-Minute Verbal Walkthrough

1. **0:00–0:45 — Problem & Architecture:** "I built Capstone 05, the Mini Blog & Content Publishing REST API at `ahsancodecraft/mini-blog-backend`, using FastAPI, SQLAlchemy 2.0, PostgreSQL 16, Alembic, and Docker. It follows clean architecture with domain entities and policies, repository contracts, service orchestration, and thin API routes."
2. **0:45–1:45 — Data Model & Migrations:** "The schema uses five tables—`users`, `posts`, `tags`, `post_tags`, and `comments`—with cascade deletes and a composite index on `posts(status, published_at)`. Alembic manages schema upgrades cleanly on both local and container startup."
3. **1:45–2:45 — Auth, Slugs & Lifecycle Rules:** "Passwords are hashed with Bcrypt and sessions use HS256 JWT bearer tokens. `HashSuffixSlugGenerator` prevents slug collisions on duplicate titles. Drafts stay isolated to their author—returning `404` to outsiders—and comments are restricted to published posts."
4. **2:45–3:45 — Moderation & Error Contracts:** "Comment deletion enforces dual ownership: either the comment author or the post author can delete a comment, while unrelated users get `403`. Validation, conflicts, missing records, and auth failures map consistently to `400`, `401`, `403`, `404`, `409`, and `422`."
5. **3:45–5:00 — Quality, CI & Cloud Deploy:** "Thirty-seven pytest cases across unit, integration, and API layers run in GitHub Actions against a PostgreSQL 16 service after `alembic upgrade head`. For deployment, `Dockerfile` and `docker-compose.yml` run migrations and Uvicorn, `config.py` normalizes `DATABASE_URL` to `postgresql+psycopg://`, and Render serves `/health` and `/docs` at `mini-blog-api-k1qf.onrender.com`."

---

## Key Architecture & Entry Files

### `app/main.py`

```python
from fastapi import FastAPI

from app.api.v1 import auth, comments, posts, tags
from app.core.config import settings

app = FastAPI(title=settings.app_name)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(auth.router, prefix=settings.api_v1_prefix)
app.include_router(posts.router, prefix=settings.api_v1_prefix)
app.include_router(comments.router, prefix=settings.api_v1_prefix)
app.include_router(tags.router, prefix=settings.api_v1_prefix)
```

### `app/db/models.py`

```python
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Index, Integer, String, Table, Text, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


post_tags = Table(
    "post_tags",
    Base.metadata,
    Column("post_id", ForeignKey("posts.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Post(Base):
    __tablename__ = "posts"
    __table_args__ = (Index("ix_posts_status_published_at", "status", "published_at"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(280), unique=True, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="DRAFT")
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    tags = relationship("Tag", secondary=post_tags, backref="posts")


class Tag(Base):
    __tablename__ = "tags"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)


class Comment(Base):
    __tablename__ = "comments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    post_id: Mapped[int] = mapped_column(ForeignKey("posts.id", ondelete="CASCADE"), nullable=False)
    author_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
```

### `app/core/security.py`

```python
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from app.core.config import settings


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(plain_password.encode("utf-8"), password_hash.encode("utf-8"))


def create_access_token(subject: str | int) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    payload = {"sub": str(subject), "exp": expire}
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict:
    return jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
```

### `app/services/post_service.py`

```python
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
        existing = self._slug_lookup(title) if self._slug_lookup is not None else set()
        slug = self.slugger.make_unique_slug(title, existing_slugs=existing)
        if self.repo.slug_exists(slug):
            existing.add(slug)
            slug = self.slugger.make_unique_slug(title, existing_slugs=existing)
        post = BlogPostEntity(None, author_id, title, slug, content, normalized_status, tags)
        return self.repo.save(post)

    def get_post_by_slug(self, slug: str, *, requester_id: int | None = None) -> BlogPostEntity:
        post = self.repo.get_by_slug(slug)
        if post is None or not ModerationPolicy.can_view_post(post, requester_id):
            raise NotFoundError("Post not found")
        return post
```

### `Dockerfile`

```dockerfile
FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

COPY app ./app
COPY alembic ./alembic
COPY alembic.ini ./alembic.ini

EXPOSE 8000

CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
```

### `docker-compose.yml`

```yaml
services:
  db:
    image: postgres:16-alpine
    container_name: mini_blog_db
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: password
      POSTGRES_DB: mini_blog_db
    ports:
      - "5433:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres -d mini_blog_db"]
      interval: 5s
      timeout: 5s
      retries: 10

  api:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: mini_blog_api
    depends_on:
      db:
        condition: service_healthy
    environment:
      APP_NAME: Mini Blog API
      API_V1_PREFIX: /api/v1
      DATABASE_URL: postgresql+psycopg://postgres:password@db:5432/mini_blog_db
      JWT_SECRET_KEY: change-me-in-production
      JWT_ALGORITHM: HS256
      ACCESS_TOKEN_EXPIRE_MINUTES: 60
      LOG_LEVEL: INFO
      PORT: 8000
    ports:
      - "8000:8000"
    healthcheck:
      test: ["CMD-SHELL", "python -c \"import urllib.request; urllib.request.urlopen('http://localhost:8000/health').read()\""]
      interval: 10s
      timeout: 5s
      retries: 5

volumes:
  pgdata:
```
