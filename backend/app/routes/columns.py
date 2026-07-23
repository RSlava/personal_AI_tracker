from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.database import get_db
from app.schemas.column import ColumnCreate, ColumnUpdate, ColumnOut
from app.services.column import ColumnService
from app.services.board import BoardService

router = APIRouter(prefix="/boards/{board_id}/columns", tags=["columns"])


async def _get_board(board_id: int, db: AsyncSession):
    board = await BoardService.get_by_id(db, board_id)
    if not board:
        raise HTTPException(status_code=404, detail="Board not found")
    return board


@router.post("", response_model=ColumnOut)
async def create_column(
    board_id: int,
    data: ColumnCreate,
    db: AsyncSession = Depends(get_db),
):
    await _get_board(board_id, db)
    return await ColumnService.create(db, board_id, data)


@router.get("", response_model=List[ColumnOut])
async def list_columns(
    board_id: int,
    db: AsyncSession = Depends(get_db),
):
    await _get_board(board_id, db)
    return await ColumnService.list_by_board(db, board_id)


@router.patch("/{column_id}", response_model=ColumnOut)
async def update_column(
    board_id: int,
    column_id: int,
    data: ColumnUpdate,
    db: AsyncSession = Depends(get_db),
):
    await _get_board(board_id, db)
    column = await ColumnService.get_by_id(db, column_id)
    if not column or column.board_id != board_id:
        raise HTTPException(status_code=404, detail="Column not found")
    return await ColumnService.update(db, column, data)


@router.delete("/{column_id}")
async def delete_column(
    board_id: int,
    column_id: int,
    db: AsyncSession = Depends(get_db),
):
    await _get_board(board_id, db)
    column = await ColumnService.get_by_id(db, column_id)
    if not column or column.board_id != board_id:
        raise HTTPException(status_code=404, detail="Column not found")
    await ColumnService.delete(db, column)
    return {"ok": True}
