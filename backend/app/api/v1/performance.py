from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.performance import DailyPnl, EquityPoint, PerformanceSummary
from app.services import performance_service

router = APIRouter(prefix="/performance", tags=["performance"])


@router.get("/summary", response_model=PerformanceSummary)
async def get_summary(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await performance_service.get_summary(db, user.id)


@router.get("/equity-curve", response_model=list[EquityPoint])
async def get_equity_curve(
    period: str = Query("30d", pattern="^(7d|30d|90d|all)$"),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await performance_service.get_equity_curve(db, user.id, period)


@router.get("/daily-pnl", response_model=list[DailyPnl])
async def get_daily_pnl(
    from_date: str | None = None,
    to_date: str | None = None,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await performance_service.get_daily_pnl(db, user.id, from_date, to_date)
