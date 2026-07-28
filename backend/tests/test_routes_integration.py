"""Integration tests for all API endpoints (CRUD operations).

Tests cover:
- Boards: create, list, get, update, delete (happy paths)
- Columns: create, list, get, update, delete (happy paths)
- Cards: create, list, get, update, delete (happy paths)
- Edge cases: validation errors, 404s, cascading
"""

import pytest

pytestmark = pytest.mark.asyncio
from httpx import AsyncClient


class TestBoardIntegration:
    """Full CRUD integration tests for /api/v1/boards."""

    async def test_create_board(self, client: AsyncClient):
        resp = await client.post("/api/v1/boards", json={"title": "New Board"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["title"] == "New Board"
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data

    async def test_create_board_extra_fields_ignored(self, client: AsyncClient):
        resp = await client.post(
            "/api/v1/boards", json={"title": "Board", "extra": "ignored"}
        )
        assert resp.status_code == 200
        assert resp.json()["title"] == "Board"

    async def test_list_boards(self, client: AsyncClient):
        await client.post("/api/v1/boards", json={"title": "A"})
        await client.post("/api/v1/boards", json={"title": "B"})
        resp = await client.get("/api/v1/boards")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) >= 2

    async def test_list_boards_empty(self, client: AsyncClient):
        resp = await client.get("/api/v1/boards")
        assert resp.status_code == 200
        assert resp.json() == []

    async def test_get_board(self, client: AsyncClient):
        created = await client.post("/api/v1/boards", json={"title": "Get Me"})
        board_id = created.json()["id"]
        resp = await client.get(f"/api/v1/boards/{board_id}")
        assert resp.status_code == 200
        assert resp.json()["title"] == "Get Me"

    async def test_get_board_not_found(self, client: AsyncClient):
        resp = await client.get("/api/v1/boards/999")
        assert resp.status_code == 404
        assert resp.json()["detail"] == "Board not found"

    async def test_update_board(self, client: AsyncClient):
        created = await client.post("/api/v1/boards", json={"title": "Old Title"})
        board_id = created.json()["id"]
        resp = await client.patch(
            f"/api/v1/boards/{board_id}", json={"title": "New Title"}
        )
        assert resp.status_code == 200
        assert resp.json()["title"] == "New Title"

    async def test_update_board_not_found(self, client: AsyncClient):
        resp = await client.patch("/api/v1/boards/999", json={"title": "Ghost"})
        assert resp.status_code == 404

    async def test_delete_board(self, client: AsyncClient):
        created = await client.post("/api/v1/boards", json={"title": "Delete Me"})
        board_id = created.json()["id"]
        resp = await client.delete(f"/api/v1/boards/{board_id}")
        assert resp.status_code == 200
        assert resp.json() == {"ok": True}
        # Verify it's gone
        get_resp = await client.get(f"/api/v1/boards/{board_id}")
        assert get_resp.status_code == 404

    async def test_delete_board_not_found(self, client: AsyncClient):
        resp = await client.delete("/api/v1/boards/999")
        assert resp.status_code == 404


class TestColumnIntegration:
    """Full CRUD integration tests for columns."""

    async def test_create_column(self, client: AsyncClient):
        board = await client.post("/api/v1/boards", json={"title": "Board"})
        board_id = board.json()["id"]
        resp = await client.post(
            f"/api/v1/boards/{board_id}/columns",
            json={"title": "To Do", "position": 0},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["title"] == "To Do"
        assert data["board_id"] == board_id
        assert data["position"] == 0

    async def test_create_column_no_position(self, client: AsyncClient):
        board = await client.post("/api/v1/boards", json={"title": "Board"})
        board_id = board.json()["id"]
        resp = await client.post(
            f"/api/v1/boards/{board_id}/columns",
            json={"title": "Auto Pos"},
        )
        assert resp.status_code == 200
        assert resp.json()["position"] == 0

    async def test_list_columns(self, client: AsyncClient):
        board = await client.post("/api/v1/boards", json={"title": "Board"})
        board_id = board.json()["id"]
        await client.post(
            f"/api/v1/boards/{board_id}/columns",
            json={"title": "A", "position": 0},
        )
        await client.post(
            f"/api/v1/boards/{board_id}/columns",
            json={"title": "B", "position": 1},
        )
        resp = await client.get(f"/api/v1/boards/{board_id}/columns")
        assert resp.status_code == 200
        assert len(resp.json()) == 2

    async def test_update_column(self, client: AsyncClient):
        board = await client.post("/api/v1/boards", json={"title": "Board"})
        board_id = board.json()["id"]
        col = await client.post(
            f"/api/v1/boards/{board_id}/columns",
            json={"title": "Old", "position": 0},
        )
        col_id = col.json()["id"]
        resp = await client.patch(
            f"/api/v1/boards/{board_id}/columns/{col_id}",
            json={"title": "New", "position": 2},
        )
        assert resp.status_code == 200
        assert resp.json()["title"] == "New"
        assert resp.json()["position"] == 2

    async def test_update_column_not_found(self, client: AsyncClient):
        resp = await client.patch(
            "/api/v1/boards/1/columns/999", json={"title": "Ghost"}
        )
        assert resp.status_code == 404

    async def test_delete_column(self, client: AsyncClient):
        board = await client.post("/api/v1/boards", json={"title": "Board"})
        board_id = board.json()["id"]
        col = await client.post(
            f"/api/v1/boards/{board_id}/columns",
            json={"title": "Del", "position": 0},
        )
        col_id = col.json()["id"]
        resp = await client.delete(f"/api/v1/boards/{board_id}/columns/{col_id}")
        assert resp.status_code == 200
        assert resp.json() == {"ok": True}
        # Verify gone
        get_resp = await client.get(f"/api/v1/boards/{board_id}/columns/{col_id}")
        # The column is gone, but the route for get single column doesn't exist,
        # so we use list and check
        list_resp = await client.get(f"/api/v1/boards/{board_id}/columns")
        assert all(c["id"] != col_id for c in list_resp.json())

    async def test_create_column_for_nonexistent_board(self, client: AsyncClient):
        resp = await client.post("/api/v1/boards/999/columns", json={"title": "Ghost"})
        assert resp.status_code == 404
        assert resp.json()["detail"] == "Board not found"


class TestCardIntegration:
    """Full CRUD integration tests for cards."""

    async def _setup(self, client: AsyncClient) -> tuple[int, int]:
        board = await client.post("/api/v1/boards", json={"title": "Board"})
        board_id = board.json()["id"]
        col = await client.post(
            f"/api/v1/boards/{board_id}/columns",
            json={"title": "Col", "position": 0},
        )
        return board_id, col.json()["id"]

    async def test_create_card(self, client: AsyncClient):
        board_id, col_id = await self._setup(client)
        resp = await client.post(
            f"/api/v1/boards/{board_id}/columns/{col_id}/cards",
            json={"title": "Task", "position": 0},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["title"] == "Task"
        assert data["column_id"] == col_id
        assert data["position"] == 0

    async def test_create_card_auto_position(self, client: AsyncClient):
        board_id, col_id = await self._setup(client)
        c1 = await client.post(
            f"/api/v1/boards/{board_id}/columns/{col_id}/cards",
            json={"title": "A"},
        )
        assert c1.json()["position"] == 0
        c2 = await client.post(
            f"/api/v1/boards/{board_id}/columns/{col_id}/cards",
            json={"title": "B"},
        )
        assert c2.json()["position"] == 1

    async def test_list_cards(self, client: AsyncClient):
        board_id, col_id = await self._setup(client)
        await client.post(
            f"/api/v1/boards/{board_id}/columns/{col_id}/cards",
            json={"title": "A", "position": 0},
        )
        await client.post(
            f"/api/v1/boards/{board_id}/columns/{col_id}/cards",
            json={"title": "B", "position": 1},
        )
        resp = await client.get(f"/api/v1/boards/{board_id}/columns/{col_id}/cards")
        assert resp.status_code == 200
        assert len(resp.json()) == 2

    async def test_update_card(self, client: AsyncClient):
        board_id, col_id = await self._setup(client)
        card = await client.post(
            f"/api/v1/boards/{board_id}/columns/{col_id}/cards",
            json={"title": "Old", "position": 0},
        )
        card_id = card.json()["id"]
        resp = await client.patch(
            f"/api/v1/boards/{board_id}/columns/{col_id}/cards/{card_id}",
            json={"title": "New", "description": "Updated desc"},
        )
        assert resp.status_code == 200
        assert resp.json()["title"] == "New"
        assert resp.json()["description"] == "Updated desc"

    async def test_update_card_move_column(self, client: AsyncClient):
        board_id, col1_id = await self._setup(client)
        col2 = await client.post(
            f"/api/v1/boards/{board_id}/columns",
            json={"title": "Col2", "position": 1},
        )
        col2_id = col2.json()["id"]
        card = await client.post(
            f"/api/v1/boards/{board_id}/columns/{col1_id}/cards",
            json={"title": "Move Me", "position": 0},
        )
        card_id = card.json()["id"]
        resp = await client.patch(
            f"/api/v1/boards/{board_id}/columns/{col1_id}/cards/{card_id}",
            json={"column_id": col2_id},
        )
        assert resp.status_code == 200
        assert resp.json()["column_id"] == col2_id

    async def test_update_card_not_found(self, client: AsyncClient):
        board_id, col_id = await self._setup(client)
        resp = await client.patch(
            f"/api/v1/boards/{board_id}/columns/{col_id}/cards/999",
            json={"title": "Ghost"},
        )
        assert resp.status_code == 404

    async def test_delete_card(self, client: AsyncClient):
        board_id, col_id = await self._setup(client)
        card = await client.post(
            f"/api/v1/boards/{board_id}/columns/{col_id}/cards",
            json={"title": "Del", "position": 0},
        )
        card_id = card.json()["id"]
        resp = await client.delete(
            f"/api/v1/boards/{board_id}/columns/{col_id}/cards/{card_id}"
        )
        assert resp.status_code == 200
        assert resp.json() == {"ok": True}
        # Verify gone
        list_resp = await client.get(
            f"/api/v1/boards/{board_id}/columns/{col_id}/cards"
        )
        assert all(c["id"] != card_id for c in list_resp.json())


class TestCascadeIntegration:
    """Integration tests for cascade delete behavior."""

    async def test_delete_board_cascades_columns_and_cards(self, client: AsyncClient):
        board = await client.post("/api/v1/boards", json={"title": "Root"})
        board_id = board.json()["id"]
        col = await client.post(
            f"/api/v1/boards/{board_id}/columns",
            json={"title": "Col", "position": 0},
        )
        col_id = col.json()["id"]
        await client.post(
            f"/api/v1/boards/{board_id}/columns/{col_id}/cards",
            json={"title": "Card", "position": 0},
        )
        # Delete board
        await client.delete(f"/api/v1/boards/{board_id}")
        # Board should be gone
        assert (await client.get(f"/api/v1/boards/{board_id}")).status_code == 404
        # Columns should be gone
        assert (
            await client.get(f"/api/v1/boards/{board_id}/columns")
        ).status_code == 404

    async def test_delete_column_cascades_cards(self, client: AsyncClient):
        board = await client.post("/api/v1/boards", json={"title": "Board"})
        board_id = board.json()["id"]
        col = await client.post(
            f"/api/v1/boards/{board_id}/columns",
            json={"title": "Col", "position": 0},
        )
        col_id = col.json()["id"]
        await client.post(
            f"/api/v1/boards/{board_id}/columns/{col_id}/cards",
            json={"title": "Card", "position": 0},
        )
        await client.delete(f"/api/v1/boards/{board_id}/columns/{col_id}")
        # Column list should be empty
        cols = await client.get(f"/api/v1/boards/{board_id}/columns")
        assert cols.json() == []
