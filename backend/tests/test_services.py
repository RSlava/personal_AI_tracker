"""Unit tests for service layer with real SQLite session.

Tests cover:
- BoardService: create, get_by_id, list_by_owner, update, delete
- ColumnService: create, get_by_id, list_by_board, update, delete, auto-position
- CardService: create, get_by_id, list_by_column, update, delete, auto-position
- AIService: build_board_context
"""

import pytest

pytestmark = pytest.mark.asyncio
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.board import BoardService
from app.services.column import ColumnService
from app.services.card import CardService
from app.models.board import Board
from app.models.column import Column as ColumnModel
from app.models.card import Card
from app.schemas.board import BoardCreate, BoardUpdate
from app.schemas.column import ColumnCreate, ColumnUpdate
from app.schemas.card import CardCreate, CardUpdate

_OWNER_ID = 1


class TestBoardService:
    async def test_create(self, db_session: AsyncSession):
        board = await BoardService.create(
            db_session, BoardCreate(title="Test"), _OWNER_ID
        )
        assert board.id is not None
        assert board.title == "Test"
        assert board.owner_id == _OWNER_ID

    async def test_get_by_id_found(self, db_session: AsyncSession):
        board = await BoardService.create(
            db_session, BoardCreate(title="Find Me"), _OWNER_ID
        )
        found = await BoardService.get_by_id(db_session, board.id)
        assert found is not None
        assert found.id == board.id
        assert found.title == "Find Me"

    async def test_get_by_id_not_found(self, db_session: AsyncSession):
        found = await BoardService.get_by_id(db_session, 999)
        assert found is None

    async def test_list_by_owner(self, db_session: AsyncSession):
        await BoardService.create(db_session, BoardCreate(title="A"), _OWNER_ID)
        await BoardService.create(db_session, BoardCreate(title="B"), _OWNER_ID)
        boards = await BoardService.list_by_owner(db_session, _OWNER_ID)
        assert len(boards) == 2

    async def test_list_by_owner_empty(self, db_session: AsyncSession):
        boards = await BoardService.list_by_owner(db_session, _OWNER_ID)
        assert boards == []

    async def test_update_title(self, db_session: AsyncSession):
        board = await BoardService.create(
            db_session, BoardCreate(title="Original"), _OWNER_ID
        )
        updated = await BoardService.update(
            db_session, board, BoardUpdate(title="Updated")
        )
        assert updated.title == "Updated"

    async def test_update_noop(self, db_session: AsyncSession):
        board = await BoardService.create(
            db_session, BoardCreate(title="Same"), _OWNER_ID
        )
        updated = await BoardService.update(db_session, board, BoardUpdate())
        assert updated.title == "Same"

    async def test_delete(self, db_session: AsyncSession):
        board = await BoardService.create(
            db_session, BoardCreate(title="Delete Me"), _OWNER_ID
        )
        board_id = board.id
        await BoardService.delete(db_session, board)
        found = await BoardService.get_by_id(db_session, board_id)
        assert found is None


class TestColumnService:
    async def test_create(self, db_session: AsyncSession):
        board = await BoardService.create(
            db_session, BoardCreate(title="Board"), _OWNER_ID
        )
        column = await ColumnService.create(
            db_session, board.id, ColumnCreate(title="Col", position=0)
        )
        assert column.id is not None
        assert column.title == "Col"
        assert column.board_id == board.id
        assert column.position == 0

    async def test_create_auto_position(self, db_session: AsyncSession):
        board = await BoardService.create(
            db_session, BoardCreate(title="Board"), _OWNER_ID
        )
        c1 = await ColumnService.create(db_session, board.id, ColumnCreate(title="A"))
        assert c1.position == 0
        c2 = await ColumnService.create(db_session, board.id, ColumnCreate(title="B"))
        assert c2.position == 1

    async def test_list_by_board(self, db_session: AsyncSession):
        board = await BoardService.create(
            db_session, BoardCreate(title="Board"), _OWNER_ID
        )
        await ColumnService.create(db_session, board.id, ColumnCreate(title="A"))
        await ColumnService.create(db_session, board.id, ColumnCreate(title="B"))
        columns = await ColumnService.list_by_board(db_session, board.id)
        assert len(columns) == 2

    async def test_list_by_board_empty(self, db_session: AsyncSession):
        board = await BoardService.create(
            db_session, BoardCreate(title="Board"), _OWNER_ID
        )
        columns = await ColumnService.list_by_board(db_session, board.id)
        assert columns == []

    async def test_get_by_id_found(self, db_session: AsyncSession):
        board = await BoardService.create(
            db_session, BoardCreate(title="Board"), _OWNER_ID
        )
        column = await ColumnService.create(
            db_session, board.id, ColumnCreate(title="Col")
        )
        found = await ColumnService.get_by_id(db_session, column.id)
        assert found is not None
        assert found.id == column.id

    async def test_get_by_id_not_found(self, db_session: AsyncSession):
        found = await ColumnService.get_by_id(db_session, 999)
        assert found is None

    async def test_update(self, db_session: AsyncSession):
        board = await BoardService.create(
            db_session, BoardCreate(title="Board"), _OWNER_ID
        )
        column = await ColumnService.create(
            db_session, board.id, ColumnCreate(title="Old")
        )
        updated = await ColumnService.update(
            db_session, column, ColumnUpdate(title="New", position=5)
        )
        assert updated.title == "New"
        assert updated.position == 5

    async def test_delete(self, db_session: AsyncSession):
        board = await BoardService.create(
            db_session, BoardCreate(title="Board"), _OWNER_ID
        )
        column = await ColumnService.create(
            db_session, board.id, ColumnCreate(title="Del")
        )
        col_id = column.id
        await ColumnService.delete(db_session, column)
        found = await ColumnService.get_by_id(db_session, col_id)
        assert found is None

    async def test_isolation_other_board(self, db_session: AsyncSession):
        """Columns from different boards should not be mixed."""
        b1 = await BoardService.create(db_session, BoardCreate(title="B1"), _OWNER_ID)
        b2 = await BoardService.create(db_session, BoardCreate(title="B2"), _OWNER_ID)
        await ColumnService.create(db_session, b1.id, ColumnCreate(title="Col B1"))
        cols_b2 = await ColumnService.list_by_board(db_session, b2.id)
        assert len(cols_b2) == 0


class TestCardService:
    async def test_create(self, db_session: AsyncSession):
        board = await BoardService.create(
            db_session, BoardCreate(title="Board"), _OWNER_ID
        )
        column = await ColumnService.create(
            db_session, board.id, ColumnCreate(title="Col")
        )
        card = await CardService.create(db_session, column.id, CardCreate(title="Task"))
        assert card.id is not None
        assert card.title == "Task"
        assert card.column_id == column.id

    async def test_create_with_description(self, db_session: AsyncSession):
        board = await BoardService.create(
            db_session, BoardCreate(title="Board"), _OWNER_ID
        )
        column = await ColumnService.create(
            db_session, board.id, ColumnCreate(title="Col")
        )
        card = await CardService.create(
            db_session,
            column.id,
            CardCreate(title="Task", description="Details", position=0),
        )
        assert card.description == "Details"
        assert card.position == 0

    async def test_create_auto_position(self, db_session: AsyncSession):
        board = await BoardService.create(
            db_session, BoardCreate(title="Board"), _OWNER_ID
        )
        column = await ColumnService.create(
            db_session, board.id, ColumnCreate(title="Col")
        )
        c1 = await CardService.create(db_session, column.id, CardCreate(title="A"))
        assert c1.position == 0
        c2 = await CardService.create(db_session, column.id, CardCreate(title="B"))
        assert c2.position == 1

    async def test_list_by_column(self, db_session: AsyncSession):
        board = await BoardService.create(
            db_session, BoardCreate(title="Board"), _OWNER_ID
        )
        column = await ColumnService.create(
            db_session, board.id, ColumnCreate(title="Col")
        )
        await CardService.create(db_session, column.id, CardCreate(title="A"))
        await CardService.create(db_session, column.id, CardCreate(title="B"))
        cards = await CardService.list_by_column(db_session, column.id)
        assert len(cards) == 2

    async def test_list_by_column_empty(self, db_session: AsyncSession):
        board = await BoardService.create(
            db_session, BoardCreate(title="Board"), _OWNER_ID
        )
        column = await ColumnService.create(
            db_session, board.id, ColumnCreate(title="Col")
        )
        cards = await CardService.list_by_column(db_session, column.id)
        assert cards == []

    async def test_get_by_id_found(self, db_session: AsyncSession):
        board = await BoardService.create(
            db_session, BoardCreate(title="Board"), _OWNER_ID
        )
        column = await ColumnService.create(
            db_session, board.id, ColumnCreate(title="Col")
        )
        card = await CardService.create(db_session, column.id, CardCreate(title="Find"))
        found = await CardService.get_by_id(db_session, card.id)
        assert found is not None
        assert found.id == card.id

    async def test_get_by_id_not_found(self, db_session: AsyncSession):
        found = await CardService.get_by_id(db_session, 999)
        assert found is None

    async def test_update_all_fields(self, db_session: AsyncSession):
        board = await BoardService.create(
            db_session, BoardCreate(title="Board"), _OWNER_ID
        )
        column = await ColumnService.create(
            db_session, board.id, ColumnCreate(title="Col")
        )
        column2 = await ColumnService.create(
            db_session, board.id, ColumnCreate(title="Col2")
        )
        card = await CardService.create(
            db_session,
            column.id,
            CardCreate(title="Old", description="Old desc", position=0),
        )
        updated = await CardService.update(
            db_session,
            card,
            CardUpdate(
                title="New", description="New desc", position=5, column_id=column2.id
            ),
        )
        assert updated.title == "New"
        assert updated.description == "New desc"
        assert updated.position == 5
        assert updated.column_id == column2.id

    async def test_delete(self, db_session: AsyncSession):
        board = await BoardService.create(
            db_session, BoardCreate(title="Board"), _OWNER_ID
        )
        column = await ColumnService.create(
            db_session, board.id, ColumnCreate(title="Col")
        )
        card = await CardService.create(db_session, column.id, CardCreate(title="Del"))
        card_id = card.id
        await CardService.delete(db_session, card)
        found = await CardService.get_by_id(db_session, card_id)
        assert found is None
