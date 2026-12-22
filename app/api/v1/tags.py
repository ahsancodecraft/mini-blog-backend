from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user
from app.db.models import TagModel, UserModel
from app.db.session import get_db
from app.schemas.post import TagCreateRequest, TagResponse
from app.services.errors import ConflictError

router = APIRouter(prefix="/tags", tags=["tags"])


@router.get("", response_model=list[TagResponse], status_code=status.HTTP_200_OK)
def list_tags(db: Session = Depends(get_db)) -> list[TagResponse]:
    rows = db.scalars(select(TagModel).order_by(TagModel.name.asc())).all()
    return [TagResponse(id=t.id, name=t.name) for t in rows]


@router.post("", response_model=TagResponse, status_code=status.HTTP_201_CREATED)
def create_tag(
    payload: TagCreateRequest,
    _current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TagResponse:
    existing = db.scalar(select(TagModel).where(TagModel.name == payload.name))
    if existing is not None:
        raise ConflictError("Tag already exists")

    tag = TagModel(name=payload.name)
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return TagResponse(id=tag.id, name=tag.name)
