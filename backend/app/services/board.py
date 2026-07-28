from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from typing import Optional, List
from app.models.board import Board
from app.schemas.board import BoardCreate, BoardUpdate


class BoardService:
    @staticmethod
    async def create(db: AsyncSession, data: BoardCreate, owner_id: int) -> Board:
        board = Board(
            title=data.title, description=data.description or "", owner_id=owner_id
        )
        db.add(board)
        await db.commit()
        await db.refresh(board)
        return board

    @staticmethod
    async def update(db: AsyncSession, board: Board, data: BoardUpdate) -> Board:
        if data.title is not None:
            board.title = data.title
        if data.description is not None:
            board.description = data.description
        await db.commit()
        await db.refresh(board)
        return board

    @staticmethod
    async def get_by_id(db: AsyncSession, board_id: int) -> Optional[Board]:
        result = await db.execute(select(Board).where(Board.id == board_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def list_by_owner(
        db: AsyncSession, owner_id: int, limit: int = 50, offset: int = 0
    ) -> List[Board]:
        result = await db.execute(
            select(Board)
            .where(Board.owner_id == owner_id)
            .order_by(Board.updated_at.desc())
            .offset(offset)
            .limit(limit)
        )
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
