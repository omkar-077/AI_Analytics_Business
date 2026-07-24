"""Pytest fixtures for API testing."""

import asyncio
from collections.abc import AsyncGenerator, Generator
from typing import Any

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config.database import Base, get_db
from app.main import app

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

engine = create_async_engine(TEST_DATABASE_URL, echo=False)
TestSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(autouse=True)
async def setup_database() -> AsyncGenerator[None, None]:
    """Create and tear down test database tables."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
    """Override database dependency for tests."""
    async with TestSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


app.dependency_overrides[get_db] = override_get_db


@pytest_asyncio.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    """Async HTTP test client."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest_asyncio.fixture
async def registered_user(client: AsyncClient) -> dict[str, Any]:
    """Create and return a registered test user."""
    payload = {
        "email": "test@example.com",
        "password": "TestPass123",
        "full_name": "Test User",
    }
    response = await client.post("/api/v1/auth/signup", json=payload)
    assert response.status_code == 201
    return response.json()


@pytest_asyncio.fixture
async def auth_headers(client: AsyncClient, registered_user: dict[str, Any]) -> dict[str, str]:
    """Return authorization headers for authenticated requests."""
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "test@example.com", "password": "TestPass123"},
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture
async def admin_headers(client: AsyncClient) -> dict[str, str]:
    """Create admin user and return auth headers."""
    payload = {
        "email": "admin@example.com",
        "password": "AdminPass123",
        "full_name": "Admin User",
    }
    signup_resp = await client.post("/api/v1/auth/signup", json=payload)
    assert signup_resp.status_code == 201

    # Manually promote to admin via direct DB update in test
    async with TestSessionLocal() as session:
        from sqlalchemy import select

        from app.models.database_models import User
        from app.authentication.enums import UserRole

        result = await session.execute(select(User).where(User.email == "admin@example.com"))
        user = result.scalar_one()
        user.role = UserRole.ADMIN
        user.is_verified = True
        await session.commit()

    login_resp = await client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "AdminPass123"},
    )
    token = login_resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture
async def analyst_headers(client: AsyncClient) -> dict[str, str]:
    """Create analyst user and return auth headers."""
    payload = {
        "email": "analyst@example.com",
        "password": "AnalystPass123",
        "full_name": "Analyst User",
        "role": "analyst",
    }
    signup_resp = await client.post("/api/v1/auth/signup", json=payload)
    assert signup_resp.status_code == 201

    async with TestSessionLocal() as session:
        from sqlalchemy import select

        from app.models.database_models import User

        result = await session.execute(select(User).where(User.email == "analyst@example.com"))
        user = result.scalar_one()
        user.is_verified = True
        await session.commit()

    login_resp = await client.post(
        "/api/v1/auth/login",
        json={"email": "analyst@example.com", "password": "AnalystPass123"},
    )
    token = login_resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
