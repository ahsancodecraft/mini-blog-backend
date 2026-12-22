from __future__ import annotations

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.db.models import PostModel, TagModel
from app.domain.post import BlogPostEntity, PostStatus


class SqlAlchemyPostRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    @staticmethod
    def _to_entity(model: PostModel) -> BlogPostEntity:
        return BlogPostEntity(
            post_id=model.id,
            author_id=model.author_id,
            title=model.title,
            slug=model.slug,
            content=model.content,
            status=model.status,
            published_at=model.published_at,
            tags=[t.name for t in model.tags],
        )

    def _get_or_create_tags(self, tag_names: list[str]) -> list[TagModel]:
        normalized = list(dict.fromkeys(t.strip().lower() for t in tag_names if t.strip()))
        if not normalized:
            return []

        existing = self.db.scalars(select(TagModel).where(TagModel.name.in_(normalized))).all()
        by_name = {t.name: t for t in existing}

        result: list[TagModel] = []
        for name in normalized:
            tag = by_name.get(name)
            if tag is None:
                tag = TagModel(name=name)
                self.db.add(tag)
                self.db.flush()
                by_name[name] = tag
            result.append(tag)
        return result

    def get_by_id(self, post_id: int) -> BlogPostEntity | None:
        model = self.db.get(PostModel, post_id)
        return self._to_entity(model) if model else None

    def get_by_slug(self, slug: str) -> BlogPostEntity | None:
        model = self.db.scalar(select(PostModel).where(PostModel.slug == slug))
        return self._to_entity(model) if model else None

    def slug_exists(self, slug: str) -> bool:
        return self.db.scalar(select(PostModel.id).where(PostModel.slug == slug)) is not None

    def save(self, post: BlogPostEntity) -> BlogPostEntity:
        tag_models = self._get_or_create_tags(post.tags)
        if post.id is None:
            model = PostModel(
                author_id=post.author_id,
                title=post.title,
                slug=post.slug,
                content=post.content,
                status=post.status,
                published_at=post.published_at,
                tags=tag_models,
            )
            self.db.add(model)
            self.db.commit()
            self.db.refresh(model)
        else:
            model = self.db.get(PostModel, post.id)
            if model is None:
                raise ValueError(f"Post {post.id} not found")
            model.title = post.title
            model.slug = post.slug
            model.content = post.content
            model.status = post.status
            model.published_at = post.published_at
            model.tags = tag_models
            self.db.commit()
            self.db.refresh(model)

        post.id = model.id
        post.published_at = model.published_at
        post.tags = [t.name for t in model.tags]
        return self._to_entity(model)

    def list_published(
        self,
        *,
        limit: int = 20,
        offset: int = 0,
        tag: str | None = None,
        search: str | None = None,
    ) -> tuple[list[BlogPostEntity], int]:
        stmt = select(PostModel).where(PostModel.status == PostStatus.PUBLISHED.value)
        count_stmt = select(func.count(PostModel.id)).where(
            PostModel.status == PostStatus.PUBLISHED.value
        )

        if tag:
            stmt = stmt.join(PostModel.tags).where(TagModel.name == tag.lower())
            count_stmt = count_stmt.join(PostModel.tags).where(TagModel.name == tag.lower())

        if search:
            pattern = f"%{search}%"
            condition = or_(PostModel.title.ilike(pattern), PostModel.content.ilike(pattern))
            stmt = stmt.where(condition)
            count_stmt = count_stmt.where(condition)

        total = self.db.scalar(count_stmt) or 0
        rows = self.db.scalars(
            stmt.order_by(PostModel.published_at.desc().nullslast(), PostModel.id.desc())
            .limit(limit)
            .offset(offset)
        ).all()
        return [self._to_entity(r) for r in rows], total

    def list_drafts_by_author(
        self,
        author_id: int,
        *,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[BlogPostEntity], int]:
        base_filter = (PostModel.author_id == author_id) & (
            PostModel.status == PostStatus.DRAFT.value
        )
        total = self.db.scalar(select(func.count(PostModel.id)).where(base_filter)) or 0
        rows = self.db.scalars(
            select(PostModel)
            .where(base_filter)
            .order_by(PostModel.id.desc())
            .limit(limit)
            .offset(offset)
        ).all()
        return [self._to_entity(r) for r in rows], total

    def delete(self, post_id: int) -> None:
        model = self.db.get(PostModel, post_id)
        if model is not None:
            self.db.delete(model)
            self.db.commit()
