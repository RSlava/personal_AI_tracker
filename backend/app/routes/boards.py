from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.database import get_db
from app.schemas.board import BoardCreate, BoardUpdate, BoardOut
from app.services.board import BoardService

router = APIRouter(prefix="/boards", tags=["boards"])


@router.post("", response_model=BoardOut)
async def create_board(
    data: BoardCreate,
    db: AsyncSession = Depends(get_db),
):
    return await BoardService.create(db, data)


@router.get("", response_model=List[BoardOut])
async def list_boards(
    db: AsyncSession = Depends(get_db),
):
    return await BoardService.list_all(db)


@router.get("/{board_id}", response_model=BoardOut)
async def get_board(
    board_id: int,
    db: AsyncSession = Depends(get_db),
):
    board = await BoardService.get_by_id(db, board_id)
    if not board:
        raise HTTPException(status_code=404, detail="Board not found")
    return board


@router.patch("/{board_id}", response_model=BoardOut)
async def update_board(
    board_id: int,
    data: BoardUpdate,
    db: AsyncSession = Depends(get_db),
):
    board = await BoardService.get_by_id(db, board_id)
    if not board:
        raise HTTPException(status_code=404, detail="Board not found")
    return await BoardService.update(db, board, data)


@router.delete("/{board_id}")
async def delete_board(
    board_id: int,
    db: AsyncSession = Depends(get_db),
):
    board = await BoardService.get_by_id(db, board_id)
    if not board:
        raise HTTPException(status_code=404, detail="Board not found")
    await BoardService.delete(db, board)
    return {"ok": True}
