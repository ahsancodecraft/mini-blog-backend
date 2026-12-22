from fastapi import APIRouter

from app.api.v1 import auth, comments, posts, tags

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(posts.router)
api_router.include_router(comments.router)
api_router.include_router(tags.router)
