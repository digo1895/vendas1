from fastapi import APIRouter

from app.api.v1 import api_keys, auth, bot, performance, positions, settings, trades, users

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(api_keys.router)
api_router.include_router(bot.router)
api_router.include_router(positions.router)
api_router.include_router(trades.router)
api_router.include_router(performance.router)
api_router.include_router(settings.router)
