from app.routes import api_router
from app.routes.auth import router as auth_router
from app.routes.boards import router as boards_router
from app.routes.columns import router as columns_router
from app.routes.cards import router as cards_router
from app.routes.ai import router as ai_router

api_router.include_router(auth_router)
api_router.include_router(boards_router)
api_router.include_router(columns_router)
api_router.include_router(cards_router)
api_router.include_router(ai_router)
