from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
from app.models.card import Card
from app.schemas.card import CardCreate, CardUpdate


class CardService:

    @staticmethod
    async def create(db: AsyncSession, column_id: int, data: CardCreate) -> Card:
        if data.position is None:
            max_pos = await db.execute(
                select(func.coalesce(func.max(Card.position), -1)).where(Card.column_id == column_id)
            )
            position = max_pos.scalar() + 1
        else:
            position = data.position
        card = Card(column_id=column_id, title=data.title, description=data.description or "", position=position)
        db.add(card)
        await db.commit()
        await db.refresh(card)
        return card

    @staticmethod
    async def get_by_id(db: AsyncSession, card_id: int) -> Optional[Card]:
        result = await db.execute(select(Card).where(Card.id == card_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def list_by_column(db: AsyncSession, column_id: int) -> list[Card]:
        result = await db.execute(
            select(Card).where(Card.column_id == column_id).order_by(Card.position)
        )
        return list(result.scalars().all())

    @staticmethod
    async def update(db: AsyncSession, card: Card, data: CardUpdate) -> Card:
        if data.title is not None:
            card.title = data.title
        if data.description is not None:
            card.description = data.description
        if data.position is not None:
            card.position = data.position
        if data.column_id is not None:
            card.column_id = data.column_id
        await db.commit()
        await db.refresh(card)
        return card

    @staticmethod
    async def delete(db: AsyncSession, card: Card):
        await db.delete(card)
        await db.commit()
