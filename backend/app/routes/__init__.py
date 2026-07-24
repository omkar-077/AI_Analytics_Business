"""API route registration."""

from fastapi import APIRouter

from app.routes import admin, agents, auth, datasets, health

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(admin.router)
api_router.include_router(datasets.router)
api_router.include_router(agents.router)
