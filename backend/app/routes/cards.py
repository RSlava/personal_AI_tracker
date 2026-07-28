from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.database import get_db
from app.schemas.card import CardCreate, CardUpdate, CardOut
from app.services.card import CardService
from app.services.column import ColumnService
from app.services.board import BoardService
from app.models.user import User
from app.dependencies import get_current_user

router = APIRouter(
    prefix="/boards/{board_id}/columns/{column_id}/cards", tags=["cards"]
)


async def _verify_access(board_id: int, db: AsyncSession, current_user: User):
    board = await BoardService.get_by_id(db, board_id)
    if not board or board.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Board not found")
    return board


@router.post("", response_model=CardOut)
async def create_card(
    board_id: int,
    column_id: int,
    data: CardCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await _verify_access(board_id, db, current_user)
    column = await ColumnService.get_by_id(db, column_id)
    if not column or column.board_id != board_id:
        raise HTTPException(status_code=404, detail="Column not found")
    return await CardService.create(db, column_id, data)


@router.get("", response_model=List[CardOut])
async def list_cards(
    board_id: int,
    column_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await _verify_access(board_id, db, current_user)
    column = await ColumnService.get_by_id(db, column_id)
    if not column or column.board_id != board_id:
        raise HTTPException(status_code=404, detail="Column not found")
    return await CardService.list_by_column(db, column_id)


@router.patch("/{card_id}", response_model=CardOut)
async def update_card(
    board_id: int,
    column_id: int,
    card_id: int,
    data: CardUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await _verify_access(board_id, db, current_user)
    card = await CardService.get_by_id(db, card_id)
    if not card or card.column_id != column_id:
        raise HTTPException(status_code=404, detail="Card not found")
    return await CardService.update(db, card, data)


@router.delete("/{card_id}")
async def delete_card(
    board_id: int,
    column_id: int,
    card_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await _verify_access(board_id, db, current_user)
    card = await CardService.get_by_id(db, card_id)
    if not card or card.column_id != column_id:
        raise HTTPException(status_code=404, detail="Card not found")
    await CardService.delete(db, card)
    return {"ok": True}
