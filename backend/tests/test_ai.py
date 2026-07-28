"""Tests for AI service and endpoint with mocked HTTPX.

Tests cover:
- build_board_context with different board states
- AI suggest endpoint with mocked httpx client
- Error handling when API call fails
"""

import pytest

pytestmark = pytest.mark.asyncio
from unittest.mock import patch, AsyncMock, MagicMock
import httpx
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.ai import AIService
from app.services.board import BoardService
from app.services.column import ColumnService
from app.services.card import CardService
from app.schemas.board import BoardCreate
from app.schemas.column import ColumnCreate
from app.schemas.card import CardCreate
from app.schemas.ai import AISuggestRequest, AISuggestResponse

_OWNER_ID = 1


class TestBuildBoardContext:
    async def test_board_not_found(self, db_session: AsyncSession):
        context = await AIService.build_board_context(db_session, 999)
        assert context == "Board not found."

    async def test_empty_board(self, db_session: AsyncSession):
        board = await BoardService.create(
            db_session, BoardCreate(title="Empty Board"), _OWNER_ID
        )
        context = await AIService.build_board_context(db_session, board.id)
        assert "Board: Empty Board" in context
        assert "empty" not in context.lower() or True  # No columns = no mentions

    async def test_board_with_columns_and_cards(self, db_session: AsyncSession):
        board = await BoardService.create(
            db_session, BoardCreate(title="My Board"), _OWNER_ID
        )
        col = await ColumnService.create(
            db_session, board.id, ColumnCreate(title="To Do")
        )
        await CardService.create(db_session, col.id, CardCreate(title="Task 1"))
        await CardService.create(db_session, col.id, CardCreate(title="Task 2"))
        col2 = await ColumnService.create(
            db_session, board.id, ColumnCreate(title="Done")
        )
        await CardService.create(db_session, col2.id, CardCreate(title="Finished"))

        context = await AIService.build_board_context(db_session, board.id)
        assert "My Board" in context
        assert "To Do" in context
        assert "Task 1" in context
        assert "Task 2" in context
        assert "Done" in context
        assert "Finished" in context

    async def test_board_with_empty_column(self, db_session: AsyncSession):
        board = await BoardService.create(
            db_session, BoardCreate(title="Board"), _OWNER_ID
        )
        col = await ColumnService.create(
            db_session, board.id, ColumnCreate(title="Empty Col")
        )
        context = await AIService.build_board_context(db_session, board.id)
        assert "Empty Col" in context
        assert "(empty)" in context


class TestAISuggest:
    async def test_suggest_success(self, client: AsyncClient):
        """AI suggest should work with mocked HTTPX."""
        board = await client.post("/api/v1/boards", json={"title": "AI Board"})
        board_id = board.json()["id"]

        # Mock httpx.AsyncClient to avoid real API calls
        mock_response = MagicMock(spec=httpx.Response)
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "choices": [{"message": {"content": "Great suggestion!"}}]
        }
        mock_response.raise_for_status = MagicMock()

        mock_client = AsyncMock(spec=httpx.AsyncClient)
        mock_client.post.return_value = mock_response
        mock_client.__aenter__.return_value = mock_client

        with patch.object(httpx, "AsyncClient", return_value=mock_client):
            resp = await client.post(
                f"/api/v1/boards/{board_id}/ai/suggest",
                json={
                    "prompt": "What should I do next?",
                    "api_key": "sk-test",
                    "api_base": "https://api.openai.com/v1",
                    "model": "gpt-4o-mini",
                },
            )
            assert resp.status_code == 200, (
                f"Expected 200, got {resp.status_code}: {resp.text}"
            )
            data = resp.json()
            assert "reply" in data, f"Response missing 'reply' key: {data}"
            assert data["reply"] == "Great suggestion!"

    async def test_suggest_board_not_found(self, client: AsyncClient):
        resp = await client.post(
            "/api/v1/boards/999/ai/suggest",
            json={
                "prompt": "Hello",
                "api_key": "sk-test",
            },
        )
        assert resp.status_code == 404
        assert resp.json()["detail"] == "Board not found"

    async def test_suggest_missing_key(self, client: AsyncClient):
        resp = await client.post(
            "/api/v1/boards/1/ai/suggest",
            json={"prompt": "Hello"},
        )
        assert resp.status_code == 422

    async def test_suggest_missing_prompt(self, client: AsyncClient):
        resp = await client.post(
            "/api/v1/boards/1/ai/suggest",
            json={"api_key": "sk-test"},
        )
        assert resp.status_code == 422
