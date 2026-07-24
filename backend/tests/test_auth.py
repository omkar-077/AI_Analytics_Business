"""Authentication API integration tests."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient) -> None:
    """Health endpoint returns healthy status."""
    response = await client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data


@pytest.mark.asyncio
async def test_signup_success(client: AsyncClient) -> None:
    """User can register with valid credentials."""
    payload = {
        "email": "newuser@example.com",
        "password": "SecurePass123",
        "full_name": "New User",
    }
    response = await client.post("/api/v1/auth/signup", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "newuser@example.com"
    assert data["full_name"] == "New User"
    assert data["role"] == "viewer"
    assert data["is_verified"] is False


@pytest.mark.asyncio
async def test_signup_duplicate_email(client: AsyncClient, registered_user: dict) -> None:
    """Duplicate email registration is rejected."""
    payload = {
        "email": "test@example.com",
        "password": "AnotherPass123",
        "full_name": "Duplicate User",
    }
    response = await client.post("/api/v1/auth/signup", json=payload)
    assert response.status_code == 409


@pytest.mark.asyncio
async def test_signup_weak_password(client: AsyncClient) -> None:
    """Weak passwords are rejected."""
    payload = {
        "email": "weak@example.com",
        "password": "weak",
        "full_name": "Weak User",
    }
    response = await client.post("/api/v1/auth/signup", json=payload)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient, registered_user: dict) -> None:
    """Valid credentials return JWT tokens."""
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "test@example.com", "password": "TestPass123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_invalid_credentials(client: AsyncClient, registered_user: dict) -> None:
    """Invalid credentials return 401."""
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "test@example.com", "password": "WrongPassword123"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_me_authenticated(client: AsyncClient, auth_headers: dict) -> None:
    """Authenticated user can fetch profile."""
    response = await client.get("/api/v1/auth/me", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"


@pytest.mark.asyncio
async def test_get_me_unauthenticated(client: AsyncClient) -> None:
    """Unauthenticated request to /me returns 403."""
    response = await client.get("/api/v1/auth/me")
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_refresh_token(client: AsyncClient, registered_user: dict) -> None:
    """Refresh token can be exchanged for new tokens."""
    login_resp = await client.post(
        "/api/v1/auth/login",
        json={"email": "test@example.com", "password": "TestPass123"},
    )
    refresh_token = login_resp.json()["refresh_token"]

    response = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert response.status_code == 200
    assert "access_token" in response.json()


@pytest.mark.asyncio
async def test_forgot_password(client: AsyncClient, registered_user: dict) -> None:
    """Forgot password always returns success message."""
    response = await client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "test@example.com"},
    )
    assert response.status_code == 200
    assert "message" in response.json()


@pytest.mark.asyncio
async def test_admin_list_users(client: AsyncClient, admin_headers: dict) -> None:
    """Admin can list users."""
    response = await client.get("/api/v1/admin/users", headers=admin_headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.asyncio
async def test_admin_forbidden_for_viewer(client: AsyncClient, auth_headers: dict) -> None:
    """Non-admin users cannot access admin endpoints."""
    response = await client.get("/api/v1/admin/users", headers=auth_headers)
    assert response.status_code == 403
