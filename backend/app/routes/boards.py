from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.database import get_db
from app.schemas.board import BoardCreate, BoardUpdate, BoardOut
from app.services.board import BoardService
from app.models.user import User
from app.dependencies import get_current_user

router = APIRouter(prefix="/boards", tags=["boards"])


@router.post("", response_model=BoardOut)
async def create_board(
    data: BoardCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await BoardService.create(db, data, owner_id=current_user.id)


@router.get("", response_model=List[BoardOut])
async def list_boards(
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await BoardService.list_by_owner(
        db, current_user.id, limit=limit, offset=offset
    )


@router.get("/{board_id}", response_model=BoardOut)
async def get_board(
    board_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    board = await BoardService.get_by_id(db, board_id)
    if not board or board.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Board not found")
    return board


@router.patch("/{board_id}", response_model=BoardOut)
async def update_board(
    board_id: int,
    data: BoardUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    board = await BoardService.get_by_id(db, board_id)
    if not board or board.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Board not found")
    return await BoardService.update(db, board, data)


@router.delete("/{board_id}")
async def delete_board(
    board_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    board = await BoardService.get_by_id(db, board_id)
    if not board or board.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Board not found")
    await BoardService.delete(db, board)
    return {"ok": True}
