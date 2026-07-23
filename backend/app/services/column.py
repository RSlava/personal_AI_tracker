from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
from app.models.column import Column
from app.schemas.column import ColumnCreate, ColumnUpdate


class ColumnService:

    @staticmethod
    async def create(db: AsyncSession, board_id: int, data: ColumnCreate) -> Column:
        if data.position is None:
            max_pos = await db.execute(
                select(func.coalesce(func.max(Column.position), -1)).where(Column.board_id == board_id)
            )
            position = max_pos.scalar() + 1
        else:
            position = data.position
        column = Column(board_id=board_id, title=data.title, position=position)
        db.add(column)
        await db.commit()
        await db.refresh(column)
        return column

    @staticmethod
    async def get_by_id(db: AsyncSession, column_id: int) -> Optional[Column]:
        result = await db.execute(select(Column).where(Column.id == column_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def list_by_board(db: AsyncSession, board_id: int) -> list[Column]:
        result = await db.execute(
            select(Column).where(Column.board_id == board_id).order_by(Column.position)
        )
        return list(result.scalars().all())

    @staticmethod
    async def update(db: AsyncSession, column: Column, data: ColumnUpdate) -> Column:
        if data.title is not None:
            column.title = data.title
        if data.position is not None:
            column.position = data.position
        await db.commit()
        await db.refresh(column)
        return column

    @staticmethod
    async def delete(db: AsyncSession, column: Column):
        await db.delete(column)
        await db.commit()
