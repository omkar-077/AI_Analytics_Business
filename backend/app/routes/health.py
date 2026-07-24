"""Health check and system routes."""

from fastapi import APIRouter

from app import __version__

router = APIRouter(tags=["System"])


@router.get("/health", summary="Health check")
async def health_check() -> dict[str, str]:
    """Return application health status."""
    return {
        "status": "healthy",
        "version": __version__,
        "service": "agentic-bi-platform",
    }


@router.get("/", summary="API root")
async def root() -> dict[str, str]:
    """API root endpoint with documentation link."""
    return {
        "message": "Agentic AI-Powered Autonomous Business Intelligence Platform",
        "docs": "/docs",
        "version": __version__,
    }
