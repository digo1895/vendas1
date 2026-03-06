from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import NotFoundError
from app.dependencies import get_current_user
from app.models.position import Position
from app.models.user import User
from app.schemas.position import PositionResponse

router = APIRouter(prefix="/positions", tags=["positions"])


@router.get("", response_model=list[PositionResponse])
async def list_positions(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Position).where(Position.user_id == user.id).order_by(Position.opened_at.desc())
    )
    return result.scalars().all()


@router.post("/{symbol}/close")
async def close_position(
    symbol: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Position).where(Position.user_id == user.id, Position.symbol == symbol)
    )
    position = result.scalar_one_or_none()
    if not position:
        raise NotFoundError(f"No open position for {symbol}")

    # TODO: Send close order to Binance via trading engine
    # For now, just remove from DB
    await db.delete(position)
    return {"message": f"Position {symbol} close requested"}


@router.post("/close-all")
async def close_all_positions(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Position).where(Position.user_id == user.id))
    positions = result.scalars().all()

    for pos in positions:
        # TODO: Send close orders to Binance
        await db.delete(pos)

    return {"message": f"Closing {len(positions)} positions"}
