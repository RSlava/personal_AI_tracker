"""Integration tests for error paths and edge cases across all routes."""

import pytest
from httpx import AsyncClient

pytestmark = pytest.mark.asyncio


class TestBoardErrorPaths:
    """Additional error path tests for /api/v1/boards endpoints."""

    async def test_update_board_empty_title_rejected(self, client: AsyncClient):
        """BoardUpdate with empty string should be rejected (422)."""
        board_resp = await client.post("/api/v1/boards", json={"title": "Board"})
        board_id = board_resp.json()["id"]
        resp = await client.patch(f"/api/v1/boards/{board_id}", json={"title": ""})
        assert resp.status_code == 422

    async def test_delete_already_deleted_board(self, client: AsyncClient):
        """Delete the same board twice should return 404 on second attempt."""
        board_resp = await client.post("/api/v1/boards", json={"title": "Delete Twice"})
        board_id = board_resp.json()["id"]
        resp1 = await client.delete(f"/api/v1/boards/{board_id}")
        assert resp1.status_code == 200
        resp2 = await client.delete(f"/api/v1/boards/{board_id}")
        assert resp2.status_code == 404

    async def test_get_board_invalid_id_string(self, client: AsyncClient):
        """Passing non-integer board_id should return 422."""
        resp = await client.get("/api/v1/boards/abc")
        assert resp.status_code == 422

    async def test_patch_board_with_extra_fields(self, client: AsyncClient):
        """Extra fields in update should be ignored, not cause errors."""
        board_resp = await client.post("/api/v1/boards", json={"title": "Board"})
        board_id = board_resp.json()["id"]
        resp = await client.patch(
            f"/api/v1/boards/{board_id}",
            json={"title": "Updated", "extra_field": "ignored"},
        )
        assert resp.status_code == 200
        assert resp.json()["title"] == "Updated"


class TestColumnErrorPaths:
    """Additional error path tests for columns endpoints."""

    async def test_create_column_empty_title(self, client: AsyncClient):
        board_resp = await client.post("/api/v1/boards", json={"title": "Board"})
        board_id = board_resp.json()["id"]
        resp = await client.post(
            f"/api/v1/boards/{board_id}/columns", json={"title": ""}
        )
        assert resp.status_code == 422

    async def test_create_column_negative_position(self, client: AsyncClient):
        board_resp = await client.post("/api/v1/boards", json={"title": "Board"})
        board_id = board_resp.json()["id"]
        resp = await client.post(
            f"/api/v1/boards/{board_id}/columns",
            json={"title": "Col", "position": -1},
        )
        assert resp.status_code == 422

    async def test_list_columns_empty_board(self, client: AsyncClient):
        """List columns for a board that has none should return empty list."""
        board_resp = await client.post("/api/v1/boards", json={"title": "Empty Board"})
        board_id = board_resp.json()["id"]
        resp = await client.get(f"/api/v1/boards/{board_id}/columns")
        assert resp.status_code == 200
        assert resp.json() == []

    async def test_update_column_empty_title(self, client: AsyncClient):
        board_resp = await client.post("/api/v1/boards", json={"title": "Board"})
        board_id = board_resp.json()["id"]
        col_resp = await client.post(
            f"/api/v1/boards/{board_id}/columns",
            json={"title": "Col", "position": 0},
        )
        col_id = col_resp.json()["id"]
        resp = await client.patch(
            f"/api/v1/boards/{board_id}/columns/{col_id}",
            json={"title": ""},
        )
        assert resp.status_code == 422

    async def test_delete_column_already_deleted(self, client: AsyncClient):
        board_resp = await client.post("/api/v1/boards", json={"title": "Board"})
        board_id = board_resp.json()["id"]
        col_resp = await client.post(
            f"/api/v1/boards/{board_id}/columns",
            json={"title": "Delete Me", "position": 0},
        )
        col_id = col_resp.json()["id"]
        await client.delete(f"/api/v1/boards/{board_id}/columns/{col_id}")
        resp = await client.delete(f"/api/v1/boards/{board_id}/columns/{col_id}")
        assert resp.status_code == 404

    async def test_list_columns_with_invalid_board_id(self, client: AsyncClient):
        resp = await client.get("/api/v1/boards/999/columns")
        assert resp.status_code == 404


class TestCardErrorPaths:
    """Additional error path tests for cards endpoints."""

    async def _setup(self, client: AsyncClient):
        """Helper: create board with column, return (board_id, column_id)."""
        b = await client.post("/api/v1/boards", json={"title": "Board"})
        board_id = b.json()["id"]
        c = await client.post(
            f"/api/v1/boards/{board_id}/columns",
            json={"title": "Col", "position": 0},
        )
        return board_id, c.json()["id"]

    async def test_create_card_empty_title(self, client: AsyncClient):
        board_id, col_id = await self._setup(client)
        resp = await client.post(
            f"/api/v1/boards/{board_id}/columns/{col_id}/cards",
            json={"title": ""},
        )
        assert resp.status_code == 422

    async def test_create_card_negative_position(self, client: AsyncClient):
        board_id, col_id = await self._setup(client)
        resp = await client.post(
            f"/api/v1/boards/{board_id}/columns/{col_id}/cards",
            json={"title": "Card", "position": -1},
        )
        assert resp.status_code == 422

    async def test_list_cards_column_not_found(self, client: AsyncClient):
        """List cards with a non-existent column_id should return 404."""
        board_resp = await client.post("/api/v1/boards", json={"title": "Board"})
        board_id = board_resp.json()["id"]
        resp = await client.get(f"/api/v1/boards/{board_id}/columns/999/cards")
        assert resp.status_code == 404
        assert resp.json()["detail"] == "Column not found"

    async def test_list_cards_wrong_board(self, client: AsyncClient):
        """List cards where column belongs to a different board."""
        b1 = await client.post("/api/v1/boards", json={"title": "B1"})
        b2 = await client.post("/api/v1/boards", json={"title": "B2"})
        col = await client.post(
            f"/api/v1/boards/{b1.json()['id']}/columns",
            json={"title": "Col", "position": 0},
        )
        # Try to list cards from b2's perspective using b1's column
        resp = await client.get(
            f"/api/v1/boards/{b2.json()['id']}/columns/{col.json()['id']}/cards"
        )
        assert resp.status_code == 404

    async def test_list_cards_empty_column(self, client: AsyncClient):
        board_id, col_id = await self._setup(client)
        resp = await client.get(f"/api/v1/boards/{board_id}/columns/{col_id}/cards")
        assert resp.status_code == 200
        assert resp.json() == []

    async def test_delete_card_wrong_column(self, client: AsyncClient):
        """Try to delete a card via the wrong column path."""
        board_id, col1_id = await self._setup(client)
        col2_resp = await client.post(
            f"/api/v1/boards/{board_id}/columns",
            json={"title": "Col2", "position": 1},
        )
        col2_id = col2_resp.json()["id"]
        card_resp = await client.post(
            f"/api/v1/boards/{board_id}/columns/{col1_id}/cards",
            json={"title": "Card", "position": 0},
        )
        card_id = card_resp.json()["id"]
        resp = await client.delete(
            f"/api/v1/boards/{board_id}/columns/{col2_id}/cards/{card_id}"
        )
        assert resp.status_code == 404

    async def test_create_card_non_existent_board(self, client: AsyncClient):
        resp = await client.post(
            "/api/v1/boards/999/columns/1/cards",
            json={"title": "Card"},
        )
        assert resp.status_code == 404

    async def test_update_card_with_extra_fields(self, client: AsyncClient):
        """Extra fields in card update should be ignored."""
        board_id, col_id = await self._setup(client)
        card_resp = await client.post(
            f"/api/v1/boards/{board_id}/columns/{col_id}/cards",
            json={"title": "Card", "position": 0},
        )
        card_id = card_resp.json()["id"]
        resp = await client.patch(
            f"/api/v1/boards/{board_id}/columns/{col_id}/cards/{card_id}",
            json={"title": "Updated", "extra_field": "ignored"},
        )
        assert resp.status_code == 200
        assert resp.json()["title"] == "Updated"
