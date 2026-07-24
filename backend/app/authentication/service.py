"""Authentication business logic service."""

from datetime import UTC, datetime, timedelta
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.authentication.enums import UserRole
from app.authentication.repository import UserRepository
from app.authentication.schemas import (
    ForgotPasswordRequest,
    RefreshTokenRequest,
    ResetPasswordRequest,
    TokenResponse,
    UserLoginRequest,
    UserResponse,
    UserSignupRequest,
    VerifyEmailRequest,
)
from app.authentication.security import (
    create_access_token,
    create_refresh_token_value,
    generate_reset_token,
    generate_verification_token,
    get_reset_token_expiry,
    hash_password,
    hash_token,
    verify_password,
)
from app.config import get_settings
from app.services.email_service import EmailService

settings = get_settings()


class AuthService:
    """Handles user registration, login, token management, and password flows."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.user_repo = UserRepository(session)
        self.email_service = EmailService()

    async def signup(self, request: UserSignupRequest) -> UserResponse:
        """Register a new user and send verification email."""
        existing = await self.user_repo.get_by_email(request.email)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An account with this email already exists",
            )

        # Only admins can assign elevated roles during signup in production;
        # default to viewer unless explicitly allowed
        role = request.role
        if role in (UserRole.ADMIN, UserRole.MANAGER):
            role = UserRole.VIEWER

        verification_token = generate_verification_token()
        user = await self.user_repo.create(
            email=request.email,
            hashed_password=hash_password(request.password),
            full_name=request.full_name,
            role=role,
            verification_token=verification_token,
        )

        self.email_service.send_verification_email(
            to_email=user.email,
            token=verification_token,
            full_name=user.full_name,
        )

        return UserResponse.model_validate(user)

    async def login(self, request: UserLoginRequest) -> TokenResponse:
        """Authenticate user and return JWT token pair."""
        user = await self.user_repo.get_by_email(request.email)
        if not user or not verify_password(request.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is deactivated. Contact administrator.",
            )

        access_token = create_access_token(subject=user.id, role=user.role.value)
        refresh_token_value = create_refresh_token_value()
        refresh_token_hash = hash_token(refresh_token_value)
        expires_at = datetime.now(UTC) + timedelta(days=settings.refresh_token_expire_days)

        await self.user_repo.store_refresh_token(
            user_id=user.id,
            token_hash=refresh_token_hash,
            expires_at=expires_at,
        )

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token_value,
            expires_in=settings.access_token_expire_minutes * 60,
        )

    async def refresh_tokens(self, request: RefreshTokenRequest) -> TokenResponse:
        """Rotate refresh token and issue new access token."""
        token_hash = hash_token(request.refresh_token)
        stored_token = await self.user_repo.get_refresh_token(token_hash)

        if not stored_token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token",
            )

        if stored_token.expires_at.replace(tzinfo=UTC) < datetime.now(UTC):
            await self.user_repo.revoke_refresh_token(stored_token)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token expired",
            )

        user = await self.user_repo.get_by_id(stored_token.user_id)
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive",
            )

        # Rotate refresh token
        await self.user_repo.revoke_refresh_token(stored_token)

        new_refresh_value = create_refresh_token_value()
        new_refresh_hash = hash_token(new_refresh_value)
        expires_at = datetime.now(UTC) + timedelta(days=settings.refresh_token_expire_days)

        await self.user_repo.store_refresh_token(
            user_id=user.id,
            token_hash=new_refresh_hash,
            expires_at=expires_at,
        )

        access_token = create_access_token(subject=user.id, role=user.role.value)

        return TokenResponse(
            access_token=access_token,
            refresh_token=new_refresh_value,
            expires_in=settings.access_token_expire_minutes * 60,
        )

    async def verify_email(self, request: VerifyEmailRequest) -> UserResponse:
        """Verify user email with token."""
        user = await self.user_repo.get_by_verification_token(request.token)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired verification token",
            )

        user.is_verified = True
        user.verification_token = None
        user = await self.user_repo.update(user)

        return UserResponse.model_validate(user)

    async def forgot_password(self, request: ForgotPasswordRequest) -> dict[str, str]:
        """Initiate password reset flow."""
        user = await self.user_repo.get_by_email(request.email)

        # Always return success to prevent email enumeration
        if user and user.is_active:
            reset_token = generate_reset_token()
            user.reset_token = reset_token
            user.reset_token_expires = get_reset_token_expiry()
            await self.user_repo.update(user)

            self.email_service.send_password_reset_email(
                to_email=user.email,
                token=reset_token,
                full_name=user.full_name,
            )

        return {"message": "If the email exists, a password reset link has been sent"}

    async def reset_password(self, request: ResetPasswordRequest) -> dict[str, str]:
        """Reset password using reset token."""
        user = await self.user_repo.get_by_reset_token(request.token)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired reset token",
            )

        if not user.reset_token_expires or user.reset_token_expires.replace(tzinfo=UTC) < datetime.now(UTC):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Reset token has expired",
            )

        user.hashed_password = hash_password(request.new_password)
        user.reset_token = None
        user.reset_token_expires = None
        await self.user_repo.update(user)
        await self.user_repo.revoke_all_user_tokens(user.id)

        return {"message": "Password reset successfully"}

    async def get_current_user_profile(self, user_id: UUID) -> UserResponse:
        """Return authenticated user's profile."""
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )
        return UserResponse.model_validate(user)

    async def logout(self, refresh_token: str) -> dict[str, str]:
        """Revoke refresh token on logout."""
        token_hash = hash_token(refresh_token)
        stored_token = await self.user_repo.get_refresh_token(token_hash)
        if stored_token:
            await self.user_repo.revoke_refresh_token(stored_token)
        return {"message": "Logged out successfully"}
