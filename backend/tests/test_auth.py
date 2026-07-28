"""Tests for authentication and authorization.

Tests cover:
- Auth schema validation (UserCreate, UserLogin, Token, UserOut)
- Register endpoint (success, duplicate username/email)
- Login endpoint (success, wrong password, nonexistent user)
- GET /auth/me (with valid token, no token, invalid token)
- Cross-user board isolation
"""

import pytest

pytestmark = pytest.mark.asyncio
from httpx import AsyncClient
from app.dependencies import get_current_user
from app.services.auth import AuthService
from app.main import app


class TestAuthSchemas:
    def test_user_create_valid(self):
        from app.schemas.auth import UserCreate

        u = UserCreate(username="alice", email="a@b.com", password="secret123")
        assert u.username == "alice"

    def test_user_create_short_password(self):
        from app.schemas.auth import UserCreate

        with pytest.raises(ValueError):
            UserCreate(username="alice", email="a@b.com", password="ab")

    def test_user_create_empty_username(self):
        from app.schemas.auth import UserCreate

        with pytest.raises(ValueError):
            UserCreate(username="  ", email="a@b.com", password="secret123")

    def test_token_schema(self):
        from app.schemas.auth import Token

        t = Token(access_token="xyz")
        assert t.token_type == "bearer"

    def test_user_out_from_attributes(self):
        from app.schemas.auth import UserOut
        from datetime import datetime

        now = datetime.now()
        u = UserOut.model_validate(
            {"id": 1, "username": "alice", "email": "a@b.com", "created_at": now}
        )
        assert u.id == 1
        assert u.username == "alice"


class TestAuthRegister:
    async def test_register_success(self, client: AsyncClient):
        resp = await client.post(
            "/api/v1/auth/register",
            json={
                "username": "newuser",
                "email": "new@test.com",
                "password": "secret123",
            },
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["username"] == "newuser"
        assert data["email"] == "new@test.com"
        assert "id" in data
        assert "password" not in data

    async def test_register_duplicate_username(self, client: AsyncClient):
        await client.post(
            "/api/v1/auth/register",
            json={
                "username": "dup",
                "email": "a@test.com",
                "password": "secret123",
            },
        )
        resp = await client.post(
            "/api/v1/auth/register",
            json={
                "username": "dup",
                "email": "b@test.com",
                "password": "secret123",
            },
        )
        assert resp.status_code == 400
        assert "already taken" in resp.json()["detail"]

    async def test_register_duplicate_email(self, client: AsyncClient):
        await client.post(
            "/api/v1/auth/register",
            json={
                "username": "user1",
                "email": "same@test.com",
                "password": "secret123",
            },
        )
        resp = await client.post(
            "/api/v1/auth/register",
            json={
                "username": "user2",
                "email": "same@test.com",
                "password": "secret123",
            },
        )
        assert resp.status_code == 400
        assert "already taken" in resp.json()["detail"]


class TestAuthLogin:
    async def test_login_success(self, client: AsyncClient):
        await client.post(
            "/api/v1/auth/register",
            json={
                "username": "logintest",
                "email": "login@test.com",
                "password": "mypassword",
            },
        )
        resp = await client.post(
            "/api/v1/auth/login",
            json={
                "username": "logintest",
                "password": "mypassword",
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    async def test_login_wrong_password(self, client: AsyncClient):
        await client.post(
            "/api/v1/auth/register",
            json={
                "username": "wp",
                "email": "wp@test.com",
                "password": "correctpw",
            },
        )
        resp = await client.post(
            "/api/v1/auth/login",
            json={
                "username": "wp",
                "password": "wrongpw",
            },
        )
        assert resp.status_code == 401

    async def test_login_nonexistent_user(self, client: AsyncClient):
        resp = await client.post(
            "/api/v1/auth/login",
            json={
                "username": "nobody",
                "password": "whatever",
            },
        )
        assert resp.status_code == 401


class TestAuthMe:
    async def test_me_with_valid_token(self, client: AsyncClient, clear_auth_override):
        await client.post(
            "/api/v1/auth/register",
            json={
                "username": "metest",
                "email": "me@test.com",
                "password": "pw12345",
            },
        )
        login_resp = await client.post(
            "/api/v1/auth/login",
            json={
                "username": "metest",
                "password": "pw12345",
            },
        )
        token = login_resp.json()["access_token"]
        resp = await client.get(
            "/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"}
        )
        assert resp.status_code == 200
        assert resp.json()["username"] == "metest"

    async def test_me_no_token(self, client: AsyncClient, clear_auth_override):
        resp = await client.get("/api/v1/auth/me")
        assert resp.status_code in (401, 403)

    async def test_me_invalid_token(self, client: AsyncClient, clear_auth_override):
        resp = await client.get(
            "/api/v1/auth/me", headers={"Authorization": "Bearer invalidtoken123"}
        )
        assert resp.status_code == 401

    async def test_me_expired_token(self, client: AsyncClient, clear_auth_override):
        from jose import jwt
        from app.config import settings
        from datetime import datetime, timedelta, timezone

        expired = jwt.encode(
            {"sub": "1", "exp": datetime.now(timezone.utc) - timedelta(hours=1)},
            settings.SECRET_KEY,
            algorithm="HS256",
        )
        resp = await client.get(
            "/api/v1/auth/me", headers={"Authorization": f"Bearer {expired}"}
        )
        assert resp.status_code == 401


class TestCrossUserIsolation:
    """User A should not see User B's boards."""

    async def _register_and_login(
        self, client: AsyncClient, username: str, email: str
    ) -> str:
        await client.post(
            "/api/v1/auth/register",
            json={
                "username": username,
                "email": email,
                "password": "pw12345",
            },
        )
        resp = await client.post(
            "/api/v1/auth/login",
            json={
                "username": username,
                "password": "pw12345",
            },
        )
        return resp.json()["access_token"]

    async def test_user_sees_only_own_boards(
        self, client: AsyncClient, clear_auth_override
    ):
        token_a = await self._register_and_login(client, "user_a", "a@test.com")
        token_b = await self._register_and_login(client, "user_b", "b@test.com")

        # User A creates a board
        resp = await client.post(
            "/api/v1/boards",
            json={"title": "A's Board"},
            headers={"Authorization": f"Bearer {token_a}"},
        )
        assert resp.status_code == 200
        board_a_id = resp.json()["id"]

        # User B lists boards — should see 0
        resp = await client.get(
            "/api/v1/boards", headers={"Authorization": f"Bearer {token_b}"}
        )
        assert resp.status_code == 200
        assert resp.json() == []

        # User B tries to access A's board — should 404
        resp = await client.get(
            f"/api/v1/boards/{board_a_id}",
            headers={"Authorization": f"Bearer {token_b}"},
        )
        assert resp.status_code == 404

    async def test_user_cannot_access_others_columns(
        self, client: AsyncClient, clear_auth_override
    ):
        token_a = await self._register_and_login(client, "col_a", "cola@test.com")
        token_b = await self._register_and_login(client, "col_b", "colb@test.com")

        # User A creates a board with a column
        board_resp = await client.post(
            "/api/v1/boards",
            json={"title": "A's Board"},
            headers={"Authorization": f"Bearer {token_a}"},
        )
        board_id = board_resp.json()["id"]
        col_resp = await client.post(
            f"/api/v1/boards/{board_id}/columns",
            json={"title": "A's Col"},
            headers={"Authorization": f"Bearer {token_a}"},
        )
        col_id = col_resp.json()["id"]

        # User B tries to access A's column — 404
        resp = await client.get(
            f"/api/v1/boards/{board_id}/columns",
            headers={"Authorization": f"Bearer {token_b}"},
        )
        assert resp.status_code == 404

        resp = await client.patch(
            f"/api/v1/boards/{board_id}/columns/{col_id}",
            json={"title": "Hacked"},
            headers={"Authorization": f"Bearer {token_b}"},
        )
        assert resp.status_code == 404

    async def test_user_cannot_access_others_cards(
        self, client: AsyncClient, clear_auth_override
    ):
        token_a = await self._register_and_login(client, "card_a", "carda@test.com")
        token_b = await self._register_and_login(client, "card_b", "cardb@test.com")

        # User A creates board + column + card
        b = await client.post(
            "/api/v1/boards",
            json={"title": "A's Board"},
            headers={"Authorization": f"Bearer {token_a}"},
        )
        c = await client.post(
            f"/api/v1/boards/{b.json()['id']}/columns",
            json={"title": "A's Col"},
            headers={"Authorization": f"Bearer {token_a}"},
        )
        card_resp = await client.post(
            f"/api/v1/boards/{b.json()['id']}/columns/{c.json()['id']}/cards",
            json={"title": "A's Card"},
            headers={"Authorization": f"Bearer {token_a}"},
        )
        card_id = card_resp.json()["id"]

        # User B tries to access — 404
        resp = await client.get(
            f"/api/v1/boards/{b.json()['id']}/columns/{c.json()['id']}/cards",
            headers={"Authorization": f"Bearer {token_b}"},
        )
        assert resp.status_code == 404

        resp = await client.patch(
            f"/api/v1/boards/{b.json()['id']}/columns/{c.json()['id']}/cards/{card_id}",
            json={"title": "Hacked"},
            headers={"Authorization": f"Bearer {token_b}"},
        )
        assert resp.status_code == 404
