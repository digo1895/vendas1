from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.bot import BotStatusResponse
from app.services import bot_manager

router = APIRouter(prefix="/bot", tags=["bot"])


@router.get("/status", response_model=BotStatusResponse)
async def get_status(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await bot_manager.get_bot_status(db, user.id)


@router.post("/start", response_model=BotStatusResponse)
async def start(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await bot_manager.start_bot(db, user.id)


@router.post("/stop", response_model=BotStatusResponse)
async def stop(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await bot_manager.stop_bot(db, user.id)
