"""Admin panel API routes."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.authentication.enums import UserRole
from app.authentication.repository import UserRepository
from app.authentication.schemas import UserResponse
from app.config.database import get_db
from app.dependencies.auth import require_admin
from app.models.database_models import User

router = APIRouter(prefix="/admin", tags=["Admin"])


class UserRoleUpdateRequest(BaseModel):
    """Request to update a user's role."""

    role: UserRole


class SystemStatsResponse(BaseModel):
    """System analytics summary."""

    total_users: int
    active_users: int
    verified_users: int


@router.get(
    "/users",
    response_model=list[UserResponse],
    summary="List all users (Admin only)",
)
async def list_users(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
) -> list[UserResponse]:
    """List all registered users with pagination."""
    repo = UserRepository(db)
    users = await repo.list_all(skip=skip, limit=limit)
    return [UserResponse.model_validate(u) for u in users]


@router.patch(
    "/users/{user_id}/role",
    response_model=UserResponse,
    summary="Update user role (Admin only)",
)
async def update_user_role(
    user_id: UUID,
    request: UserRoleUpdateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin),
) -> UserResponse:
    """Update a user's RBAC role."""
    repo = UserRepository(db)
    user = await repo.get_by_id(user_id)

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    if user.id == current_user.id and request.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot demote your own admin account",
        )

    user.role = request.role
    user = await repo.update(user)
    return UserResponse.model_validate(user)


@router.patch(
    "/users/{user_id}/deactivate",
    response_model=UserResponse,
    summary="Deactivate user (Admin only)",
)
async def deactivate_user(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin),
) -> UserResponse:
    """Deactivate a user account."""
    repo = UserRepository(db)
    user = await repo.get_by_id(user_id)

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    if user.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot deactivate your own account",
        )

    user.is_active = False
    user = await repo.update(user)
    await repo.revoke_all_user_tokens(user.id)
    return UserResponse.model_validate(user)


@router.get(
    "/stats",
    response_model=SystemStatsResponse,
    summary="System analytics (Admin only)",
)
async def get_system_stats(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
) -> SystemStatsResponse:
    """Return system-wide analytics."""
    repo = UserRepository(db)
    users = await repo.list_all(skip=0, limit=10000)
    return SystemStatsResponse(
        total_users=len(users),
        active_users=sum(1 for u in users if u.is_active),
        verified_users=sum(1 for u in users if u.is_verified),
    )
