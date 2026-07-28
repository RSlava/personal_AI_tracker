import json
import httpx
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.ai import AISuggestRequest, AISuggestResponse, AIAction
from app.services.board import BoardService
from app.services.column import ColumnService
from app.services.card import CardService
from app.schemas.board import BoardCreate, BoardUpdate
from app.schemas.column import ColumnCreate, ColumnUpdate
from app.schemas.card import CardCreate, CardUpdate

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "create_card",
            "description": "Create a new card in a specific column",
            "parameters": {
                "type": "object",
                "properties": {
                    "column_id": {
                        "type": "integer",
                        "description": "ID of the column to add the card to",
                    },
                    "title": {"type": "string", "description": "Title of the card"},
                    "description": {
                        "type": "string",
                        "description": "Optional description",
                    },
                },
                "required": ["column_id", "title"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_column",
            "description": "Create a new column in the board",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Title of the column"},
                },
                "required": ["title"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "update_card",
            "description": "Update a card's title, description, or move it to another column",
            "parameters": {
                "type": "object",
                "properties": {
                    "card_id": {
                        "type": "integer",
                        "description": "ID of the card to update",
                    },
                    "title": {"type": "string", "description": "New title"},
                    "description": {"type": "string", "description": "New description"},
                    "column_id": {
                        "type": "integer",
                        "description": "Move to this column ID",
                    },
                },
                "required": ["card_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "delete_card",
            "description": "Delete a card by its ID",
            "parameters": {
                "type": "object",
                "properties": {
                    "card_id": {
                        "type": "integer",
                        "description": "ID of the card to delete",
                    },
                },
                "required": ["card_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "rename_board",
            "description": "Rename the board",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "New title for the board",
                    },
                },
                "required": ["title"],
            },
        },
    },
]


class AIService:
    @staticmethod
    async def build_board_context(db: AsyncSession, board_id: int) -> str:
        board = await BoardService.get_by_id(db, board_id)
        if not board:
            return "Board not found."

        columns = await ColumnService.list_by_board(db, board_id)
        lines = [f"Board: {board.title} (ID: {board_id})"]
        for col in columns:
            cards = await CardService.list_by_column(db, col.id)
            card_titles = (
                ", ".join(f'"{c.title}" (ID: {c.id})' for c in cards) or "(empty)"
            )
            lines.append(f"  Column '{col.title}' (ID: {col.id}): {card_titles}")
        return "\n".join(lines)

    @staticmethod
    async def _execute_tool(
        db: AsyncSession, board_id: int, tool_name: str, args: dict
    ) -> AIAction:
        try:
            if tool_name == "create_card":
                col = await ColumnService.get_by_id(db, args["column_id"])
                if not col or col.board_id != board_id:
                    return AIAction(
                        action_type="error",
                        description=f"Column {args['column_id']} not found",
                        result="failed",
                    )
                card = await CardService.create(
                    db,
                    args["column_id"],
                    CardCreate(
                        title=args["title"], description=args.get("description", "")
                    ),
                )
                return AIAction(
                    action_type="create_card",
                    description=f"Created card '{card.title}' in column '{col.title}'",
                    result="success",
                )

            elif tool_name == "create_column":
                col = await ColumnService.create(
                    db, board_id, ColumnCreate(title=args["title"])
                )
                return AIAction(
                    action_type="create_column",
                    description=f"Created column '{col.title}'",
                    result="success",
                )

            elif tool_name == "update_card":
                card = await CardService.get_by_id(db, args["card_id"])
                if not card:
                    return AIAction(
                        action_type="error",
                        description=f"Card {args['card_id']} not found",
                        result="failed",
                    )
                update = CardUpdate(
                    title=args.get("title"),
                    description=args.get("description"),
                    column_id=args.get("column_id"),
                )
                await CardService.update(db, card, update)
                parts = [f"updated card {args['card_id']}"]
                if args.get("title"):
                    parts.append(f"title='{args['title']}'")
                return AIAction(
                    action_type="update_card",
                    description=", ".join(parts),
                    result="success",
                )

            elif tool_name == "delete_card":
                card = await CardService.get_by_id(db, args["card_id"])
                if not card:
                    return AIAction(
                        action_type="error",
                        description=f"Card {args['card_id']} not found",
                        result="failed",
                    )
                await CardService.delete(db, card)
                return AIAction(
                    action_type="delete_card",
                    description=f"Deleted card {args['card_id']}",
                    result="success",
                )

            elif tool_name == "rename_board":
                board = await BoardService.get_by_id(db, board_id)
                if not board:
                    return AIAction(
                        action_type="error",
                        description="Board not found",
                        result="failed",
                    )
                await BoardService.update(db, board, BoardUpdate(title=args["title"]))
                return AIAction(
                    action_type="rename_board",
                    description=f"Renamed board to '{args['title']}'",
                    result="success",
                )

            else:
                return AIAction(
                    action_type="error",
                    description=f"Unknown tool: {tool_name}",
                    result="failed",
                )
        except Exception as e:
            return AIAction(
                action_type="error",
                description=f"Error executing {tool_name}: {e}",
                result="failed",
            )

    @staticmethod
    async def suggest(
        db: AsyncSession, board_id: int, req: AISuggestRequest
    ) -> AISuggestResponse:
        context = await AIService.build_board_context(db, board_id)
        system_prompt = (
            "You are a Kanban assistant. You can read the board state and perform actions "
            "using the available tools. When the user asks you to do something, call the "
            "appropriate tool. Respond conversationally about what you did."
        )
        messages = [
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": f"Board state:\n{context}\n\nUser: {req.prompt}",
            },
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
                    "tools": TOOLS,
                },
                timeout=30,
            )
            resp.raise_for_status()
            data = resp.json()
            choice = data["choices"][0]["message"]
            reply = choice.get("content") or ""
            tool_calls = choice.get("tool_calls") or []

            actions: list[AIAction] = []
            for tc in tool_calls:
                if tc.get("type") == "function":
                    tool_name = tc["function"]["name"]
                    args = json.loads(tc["function"]["arguments"])
                    action = await AIService._execute_tool(
                        db, board_id, tool_name, args
                    )
                    actions.append(action)

        return AISuggestResponse(reply=reply, actions=actions)
