from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import CommentModel
from app.domain.post import CommentEntity


class SqlAlchemyCommentRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    @staticmethod
    def _to_entity(model: CommentModel) -> CommentEntity:
        return CommentEntity(
            comment_id=model.id,
            post_id=model.post_id,
            author_id=model.author_id,
            body=model.body,
            created_at=model.created_at,
        )

    def get_by_id(self, comment_id: int) -> CommentEntity | None:
        model = self.db.get(CommentModel, comment_id)
        return self._to_entity(model) if model else None

    def list_by_post(self, post_id: int) -> list[CommentEntity]:
        rows = self.db.scalars(
            select(CommentModel).where(CommentModel.post_id == post_id).order_by(CommentModel.id.asc())
        ).all()
        return [self._to_entity(r) for r in rows]

    def save(self, comment: CommentEntity) -> CommentEntity:
        if comment.comment_id is None:
            model = CommentModel(
                post_id=comment.post_id,
                author_id=comment.author_id,
                body=comment.body,
            )
            self.db.add(model)
            self.db.commit()
            self.db.refresh(model)
        else:
            model = self.db.get(CommentModel, comment.comment_id)
            if model is None:
                raise ValueError(f"Comment {comment.comment_id} not found")
            model.body = comment.body
            self.db.commit()
            self.db.refresh(model)

        comment.comment_id = model.id
        comment.created_at = model.created_at
        return self._to_entity(model)

    def delete(self, comment_id: int) -> None:
        model = self.db.get(CommentModel, comment_id)
        if model is not None:
            self.db.delete(model)
            self.db.commit()
