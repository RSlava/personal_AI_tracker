from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.schemas.ai import AISuggestRequest, AISuggestResponse
from app.services.ai import AIService
from app.services.board import BoardService

router = APIRouter(prefix="/boards/{board_id}/ai", tags=["ai"])


@router.post("/suggest", response_model=AISuggestResponse)
async def ai_suggest(
    board_id: int,
    req: AISuggestRequest,
    db: AsyncSession = Depends(get_db),
):
    board = await BoardService.get_by_id(db, board_id)
    if not board:
        raise HTTPException(status_code=404, detail="Board not found")
    return await AIService.suggest(db, board_id, req)
