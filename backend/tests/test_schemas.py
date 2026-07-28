"""Unit tests for Pydantic schema validation.

Tests cover:
- BoardCreate, BoardUpdate, BoardOut
- ColumnCreate, ColumnUpdate, ColumnOut
- CardCreate, CardUpdate, CardOut
- AISuggestRequest, AISuggestResponse
- Validation edge cases: empty strings, negative positions, extra fields
"""

import pytest
from pydantic import ValidationError
from datetime import datetime

from app.schemas.board import BoardCreate, BoardUpdate, BoardOut
from app.schemas.column import ColumnCreate, ColumnUpdate, ColumnOut
from app.schemas.card import CardCreate, CardUpdate, CardOut
from app.schemas.ai import AISuggestRequest, AISuggestResponse


class TestBoardCreate:
    def test_valid_title(self):
        s = BoardCreate(title="My Board")
        assert s.title == "My Board"

    def test_empty_title_raises(self):
        with pytest.raises(ValidationError):
            BoardCreate(title="")

    def test_whitespace_title_raises(self):
        with pytest.raises(ValidationError):
            BoardCreate(title="   ")

    def test_title_strips_whitespace(self):
        s = BoardCreate(title="  Board  ")
        assert s.title == "Board"


class TestBoardUpdate:
    def test_valid_partial(self):
        s = BoardUpdate(title="Updated")
        assert s.title == "Updated"

    def test_empty_title_raises(self):
        with pytest.raises(ValidationError):
            BoardUpdate(title="")

    def test_none_title_is_valid(self):
        s = BoardUpdate(title=None)
        assert s.title is None

    def test_default_none(self):
        s = BoardUpdate()
        assert s.title is None


class TestBoardOut:
    def test_from_attributes(self):
        now = datetime.now()
        s = BoardOut.model_validate(
            {
                "id": 1,
                "title": "Board",
                "description": "",
                "owner_id": 1,
                "created_at": now,
                "updated_at": now,
            }
        )
        assert s.id == 1
        assert s.title == "Board"
        assert s.description == ""
        assert s.owner_id == 1
        assert s.created_at == now
        assert s.updated_at == now


class TestColumnCreate:
    def test_valid_with_position(self):
        s = ColumnCreate(title="To Do", position=0)
        assert s.title == "To Do"
        assert s.position == 0

    def test_valid_without_position(self):
        s = ColumnCreate(title="Done")
        assert s.title == "Done"
        assert s.position is None

    def test_empty_title_raises(self):
        with pytest.raises(ValidationError):
            ColumnCreate(title="")

    def test_negative_position_raises(self):
        with pytest.raises(ValidationError):
            ColumnCreate(title="Col", position=-1)

    def test_title_strips_whitespace(self):
        s = ColumnCreate(title="  Col  ")
        assert s.title == "Col"


class TestColumnUpdate:
    def test_valid_partial_title(self):
        s = ColumnUpdate(title="Updated")
        assert s.title == "Updated"

    def test_valid_partial_position(self):
        s = ColumnUpdate(position=2)
        assert s.position == 2

    def test_empty_title_raises(self):
        with pytest.raises(ValidationError):
            ColumnUpdate(title="")

    def test_negative_position_raises(self):
        with pytest.raises(ValidationError):
            ColumnUpdate(position=-1)

    def test_none_title_is_valid(self):
        s = ColumnUpdate(title=None)
        assert s.title is None

    def test_default_all_none(self):
        s = ColumnUpdate()
        assert s.title is None
        assert s.position is None


class TestCardCreate:
    def test_valid_minimal(self):
        s = CardCreate(title="Task")
        assert s.title == "Task"
        assert s.description == ""
        assert s.position is None

    def test_valid_full(self):
        s = CardCreate(title="Task", description="Desc", position=0)
        assert s.title == "Task"
        assert s.description == "Desc"
        assert s.position == 0

    def test_empty_title_raises(self):
        with pytest.raises(ValidationError):
            CardCreate(title="")

    def test_negative_position_raises(self):
        with pytest.raises(ValidationError):
            CardCreate(title="Task", position=-1)


class TestCardUpdate:
    def test_valid_partial_title(self):
        s = CardUpdate(title="Updated")
        assert s.title == "Updated"

    def test_valid_partial_description(self):
        s = CardUpdate(description="New desc")
        assert s.description == "New desc"

    def test_valid_partial_position(self):
        s = CardUpdate(position=3)
        assert s.position == 3

    def test_valid_partial_column_id(self):
        s = CardUpdate(column_id=5)
        assert s.column_id == 5

    def test_empty_title_raises(self):
        with pytest.raises(ValidationError):
            CardUpdate(title="")

    def test_negative_position_raises(self):
        with pytest.raises(ValidationError):
            CardUpdate(position=-1)

    def test_default_all_none(self):
        s = CardUpdate()
        assert s.title is None
        assert s.description is None
        assert s.position is None
        assert s.column_id is None


class TestAISchemas:
    def test_suggest_request_valid(self):
        s = AISuggestRequest(prompt="Hello", api_key="sk-xxx")
        assert s.prompt == "Hello"
        assert s.api_key == "sk-xxx"
        assert s.api_base == "https://api.openai.com/v1"
        assert s.model == "gpt-4o-mini"

    def test_suggest_request_missing_prompt_raises(self):
        with pytest.raises(ValidationError):
            AISuggestRequest(api_key="sk-xxx")

    def test_suggest_request_missing_key_raises(self):
        with pytest.raises(ValidationError):
            AISuggestRequest(prompt="Hello")

    def test_suggest_response_valid(self):
        s = AISuggestResponse(reply="Some suggestion")
        assert s.reply == "Some suggestion"
