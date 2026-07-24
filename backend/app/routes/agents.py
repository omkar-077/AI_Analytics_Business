"""Agent system API routes."""

from fastapi import APIRouter

from app.agents.registry import list_agents

router = APIRouter(prefix="/agents", tags=["Agents"])


@router.get("", summary="List all agents and their status")
async def get_agents() -> list[dict]:
    """Return multi-agent system metadata including responsibilities and tools."""
    return list_agents()
