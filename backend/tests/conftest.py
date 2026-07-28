"""Shared pytest fixtures for the Kanban Board API.

Provides:
- In-memory SQLite async engine for tests
- Test session and override of the app's get_db dependency
- httpx AsyncClient fixture for all test classes
- Auto-override of auth dependency for existing tests
"""

import asyncio
from typing import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.main import app
from app.database import get_db
from app.models.base import Base
from app.models.user import User
from app.dependencies import get_current_user
from app.services.auth import AuthService

TEST_DATABASE_URL = "sqlite+aiosqlite://"

_engine = create_async_engine(
    TEST_DATABASE_URL, echo=False, connect_args={"check_same_thread": False}
)


async def _enable_foreign_keys():
    async with _engine.connect() as conn:
        await conn.execute(text("PRAGMA foreign_keys = ON"))
        await conn.commit()


_test_async_session = async_sessionmaker(
    _engine, class_=AsyncSession, expire_on_commit=False
)


@pytest_asyncio.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(autouse=True)
async def create_tables():
    async with _engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with _engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


async def _override_get_db() -> AsyncGenerator[AsyncSession, None]:
    async with _test_async_session() as session:
        try:
            await session.execute(text("PRAGMA foreign_keys = ON"))
            yield session
        finally:
            await session.close()


@pytest_asyncio.fixture(autouse=True)
async def override_dependencies():
    app.dependency_overrides[get_db] = _override_get_db

    async with _test_async_session() as session:
        await session.execute(text("PRAGMA foreign_keys = ON"))
        test_user = User(
            username="testuser",
            email="test@example.com",
            hashed_password=AuthService.hash_password("password123"),
        )
        session.add(test_user)
        await session.commit()
        await session.refresh(test_user)

        async def _override_get_current_user():
            return test_user

        app.dependency_overrides[get_current_user] = _override_get_current_user
    yield
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
def clear_auth_override():
    if get_current_user in app.dependency_overrides:
        del app.dependency_overrides[get_current_user]
    yield


@pytest_asyncio.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest_asyncio.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    async with _test_async_session() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture
async def sample_board(client: AsyncClient) -> dict:
    resp = await client.post("/api/v1/boards", json={"title": "Test Board"})
    return resp.json()


@pytest_asyncio.fixture
async def sample_column(client: AsyncClient, sample_board: dict) -> dict:
    resp = await client.post(
        f"/api/v1/boards/{sample_board['id']}/columns",
        json={"title": "To Do", "position": 0},
    )
    return resp.json()


@pytest_asyncio.fixture
async def sample_card(
    client: AsyncClient, sample_board: dict, sample_column: dict
) -> dict:
    resp = await client.post(
        f"/api/v1/boards/{sample_board['id']}/columns/{sample_column['id']}/cards",
        json={"title": "Test Card", "position": 0},
    )
    return resp.json()
