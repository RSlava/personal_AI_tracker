from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from typing import Optional, List
from app.models.board import Board
from app.schemas.board import BoardCreate, BoardUpdate


class BoardService:

    @staticmethod
    async def create(db: AsyncSession, data: BoardCreate) -> Board:
        board = Board(title=data.title)
        db.add(board)
        await db.commit()
        await db.refresh(board)
        return board

    @staticmethod
    async def get_by_id(db: AsyncSession, board_id: int) -> Optional[Board]:
        result = await db.execute(select(Board).where(Board.id == board_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def list_all(db: AsyncSession) -> List[Board]:
        result = await db.execute(select(Board).order_by(Board.updated_at.desc()))
        return list(result.scalars().all())

    @staticmethod
    async def update(db: AsyncSession, board: Board, data: BoardUpdate) -> Board:
        if data.title is not None:
            board.title = data.title
        await db.commit()
        await db.refresh(board)
        return board

    @staticmethod
    async def delete(db: AsyncSession, board: Board):
        await db.delete(board)
        await db.commit()
