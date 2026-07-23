import httpx
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.ai import AISuggestRequest, AISuggestResponse
from app.services.board import BoardService
from app.services.column import ColumnService
from app.services.card import CardService


class AIService:

    @staticmethod
    async def build_board_context(db: AsyncSession, board_id: int) -> str:
        board = await BoardService.get_by_id(db, board_id)
        if not board:
            return "Board not found."

        columns = await ColumnService.list_by_board(db, board_id)
        lines = [f"Board: {board.title}"]
        for col in columns:
            cards = await CardService.list_by_column(db, col.id)
            card_titles = ", ".join(f'"{c.title}"' for c in cards) or "(empty)"
            lines.append(f"  Column '{col.title}': {card_titles}")
        return "\n".join(lines)

    @staticmethod
    async def suggest(db: AsyncSession, board_id: int, req: AISuggestRequest) -> AISuggestResponse:
        context = await AIService.build_board_context(db, board_id)
        system_prompt = (
            "You are a Kanban assistant. The user provides a board state and a question or request. "
            "Offer actionable suggestions for cards, columns, or organization."
        )
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Board state:\n{context}\n\nUser: {req.prompt}"},
        ]

        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{req.api_base.rstrip('/')}/chat/completions",
                headers={
                    "Authorization": f"Bearer {req.api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": req.model,
                    "messages": messages,
                },
                timeout=30,
            )
            resp.raise_for_status()
            data = resp.json()
            reply = data["choices"][0]["message"]["content"]

        return AISuggestResponse(reply=reply)
