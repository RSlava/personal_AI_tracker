"""Regression tests — ensure previously fixed bugs stay fixed.

These tests capture past bugs to prevent regressions.
"""

import pytest
from httpx import AsyncClient

pytestmark = pytest.mark.asyncio


class TestCrossBoardIsolation:
    """Regression: cards/columns should not be accessible across boards."""

    async def _setup_two_boards(self, client: AsyncClient):
        b1 = await client.post("/api/v1/boards", json={"title": "Board A"})
        b2 = await client.post("/api/v1/boards", json={"title": "Board B"})
        board1, board2 = b1.json(), b2.json()
        c1 = await client.post(
            f"/api/v1/boards/{board1['id']}/columns",
            json={"title": "Col A1", "position": 0},
        )
        c2 = await client.post(
            f"/api/v1/boards/{board2['id']}/columns",
            json={"title": "Col B1", "position": 0},
        )
        col1, col2 = c1.json(), c2.json()
        card = await client.post(
            f"/api/v1/boards/{board1['id']}/columns/{col1['id']}/cards",
            json={"title": "Card", "position": 0},
        )
        return board1, board2, col1, col2, card.json()

    async def test_cannot_update_column_via_wrong_board(self, client: AsyncClient):
        """Regression: updating a column via another board's path should 404."""
        board1, board2, col1, col2, _ = await self._setup_two_boards(client)
        resp = await client.patch(
            f"/api/v1/boards/{board2['id']}/columns/{col1['id']}",
            json={"title": "Hacked"},
        )
        assert resp.status_code == 404

    async def test_cannot_delete_column_via_wrong_board(self, client: AsyncClient):
        """Regression: deleting a column via another board's path should 404."""
        board1, board2, col1, col2, _ = await self._setup_two_boards(client)
        resp = await client.delete(
            f"/api/v1/boards/{board2['id']}/columns/{col1['id']}"
        )
        assert resp.status_code == 404

    async def test_cannot_list_cards_of_wrong_board(self, client: AsyncClient):
        """Regression: listing cards from another board's column should 404."""
        board1, board2, col1, col2, _ = await self._setup_two_boards(client)
        # col1 belongs to board1, try accessing via board2
        resp = await client.get(
            f"/api/v1/boards/{board2['id']}/columns/{col1['id']}/cards"
        )
        assert resp.status_code == 404


class TestCascadeDeletion:
    """Regression: deleting parent deletes children (cascade)."""

    async def test_delete_board_cascades_columns(self, client: AsyncClient):
        """Deleting a board should cascade-delete its columns."""
        board_resp = await client.post("/api/v1/boards", json={"title": "Root"})
        board_id = board_resp.json()["id"]
        col_resp = await client.post(
            f"/api/v1/boards/{board_id}/columns",
            json={"title": "Col", "position": 0},
        )
        col_id = col_resp.json()["id"]
        # Delete the board
        await client.delete(f"/api/v1/boards/{board_id}")
        # Column should no longer be accessible
        # (trying to access via another board, but column itself is gone)
        resp = await client.patch(
            f"/api/v1/boards/{board_id}/columns/{col_id}",
            json={"title": "Ghost"},
        )
        assert resp.status_code == 404

    async def test_delete_column_cascades_cards(self, client: AsyncClient):
        """Deleting a column should cascade-delete its cards."""
        board_resp = await client.post("/api/v1/boards", json={"title": "Board"})
        board_id = board_resp.json()["id"]
        col_resp = await client.post(
            f"/api/v1/boards/{board_id}/columns",
            json={"title": "Col", "position": 0},
        )
        col_id = col_resp.json()["id"]
        card_resp = await client.post(
            f"/api/v1/boards/{board_id}/columns/{col_id}/cards",
            json={"title": "Card", "position": 0},
        )
        card_id = card_resp.json()["id"]
        # Delete the column
        await client.delete(f"/api/v1/boards/{board_id}/columns/{col_id}")
        # Card should no longer exist
        resp = await client.patch(
            f"/api/v1/boards/{board_id}/columns/{col_id}/cards/{card_id}",
            json={"title": "Ghost"},
        )
        assert resp.status_code == 404


class TestPositionConsistency:
    """Regression: auto-position behavior should be consistent."""

    async def test_columns_auto_position_after_delete(self, client: AsyncClient):
        """After deleting a column, new column positions should still work."""
        board_resp = await client.post("/api/v1/boards", json={"title": "Board"})
        board_id = board_resp.json()["id"]

        # Create 3 columns
        c1 = await client.post(
            f"/api/v1/boards/{board_id}/columns", json={"title": "A"}
        )
        c2 = await client.post(
            f"/api/v1/boards/{board_id}/columns", json={"title": "B"}
        )
        c3 = await client.post(
            f"/api/v1/boards/{board_id}/columns", json={"title": "C"}
        )
        assert c1.json()["position"] == 0
        assert c2.json()["position"] == 1
        assert c3.json()["position"] == 2

        # Delete column B
        await client.delete(f"/api/v1/boards/{board_id}/columns/{c2.json()['id']}")

        # New column should get position 3 (max+1, not fill gaps)
        c4 = await client.post(
            f"/api/v1/boards/{board_id}/columns", json={"title": "D"}
        )
        assert c4.json()["position"] == 3

    async def test_cards_auto_position_across_columns(self, client: AsyncClient):
        """Cards in different columns should have independent positions."""
        board_resp = await client.post("/api/v1/boards", json={"title": "Board"})
        board_id = board_resp.json()["id"]
        col1 = await client.post(
            f"/api/v1/boards/{board_id}/columns", json={"title": "Col1"}
        )
        col2 = await client.post(
            f"/api/v1/boards/{board_id}/columns", json={"title": "Col2"}
        )
        col1_id, col2_id = col1.json()["id"], col2.json()["id"]

        # Create cards in col1
        ca1 = await client.post(
            f"/api/v1/boards/{board_id}/columns/{col1_id}/cards",
            json={"title": "A1"},
        )
        ca2 = await client.post(
            f"/api/v1/boards/{board_id}/columns/{col1_id}/cards",
            json={"title": "A2"},
        )
        assert ca1.json()["position"] == 0
        assert ca2.json()["position"] == 1

        # Create cards in col2 — should start at 0
        cb1 = await client.post(
            f"/api/v1/boards/{board_id}/columns/{col2_id}/cards",
            json={"title": "B1"},
        )
        assert cb1.json()["position"] == 0
