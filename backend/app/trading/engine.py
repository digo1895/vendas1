import asyncio
import uuid
from datetime import datetime, timezone

import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.position import Position
from app.models.trade import Trade
from app.trading.data.market_feed import MarketFeed
from app.trading.execution.binance_client import BinanceClientWrapper
from app.trading.execution.order_manager import OrderManager
from app.trading.execution.rate_limiter import BinanceRateLimiter
from app.trading.risk.drawdown_guard import DrawdownGuard
from app.trading.risk.leverage_manager import get_effective_leverage
from app.trading.risk.stop_loss import calculate_stop_loss, calculate_take_profit, should_move_to_breakeven
from app.trading.strategy.base import Signal
from app.trading.strategy.scalping import ScalpingStrategy
from app.websocket.manager import ws_manager

logger = structlog.get_logger()


class TradingEngine:
    """
    Main trading engine for a single user.
    Orchestrates market data, strategy evaluation, risk management, and order execution.
    """

    def __init__(
        self,
        user_id: uuid.UUID,
        session_id: uuid.UUID,
        binance: BinanceClientWrapper,
        settings: dict,
    ):
        self.user_id = user_id
        self.session_id = session_id
        self.binance = binance
        self.settings = settings
        self.strategy = ScalpingStrategy()
        self.order_manager = OrderManager(binance)
        self.rate_limiter = BinanceRateLimiter(str(user_id))
        self._stop_event = asyncio.Event()
        self._feeds: dict[str, MarketFeed] = {}
        self._open_positions: dict[str, dict] = {}
        self._last_trade_time: datetime | None = None

    async def start(self):
        """Start the trading engine."""
        logger.info("Trading engine starting", user_id=str(self.user_id))

        # Get initial balance
        balance = await self.binance.get_futures_balance()
        initial_balance = balance["total"]

        # Initialize drawdown guard
        self.drawdown_guard = DrawdownGuard(
            str(self.user_id),
            self.settings.get("max_drawdown_pct", 10.0),
            initial_balance,
        )

        # Start market feeds for configured pairs
        pairs = self.settings.get("trading_pairs", ["BTCUSDT"])
        for symbol in pairs:
            feed = MarketFeed(self.binance.client, symbol)
            await feed.start()
            self._feeds[symbol] = feed

        # Sync existing positions from Binance
        existing = await self.binance.get_futures_positions()
        for pos in existing:
            self._open_positions[pos["symbol"]] = pos

        # Main loop
        try:
            while not self._stop_event.is_set():
                await self._tick()
                await asyncio.sleep(1)  # 1-second tick interval
        except Exception as e:
            logger.error("Engine error", error=str(e), user_id=str(self.user_id))
            await ws_manager.send_to_user(self.user_id, "error", {"message": str(e)})
            raise
        finally:
            await self._cleanup()

    async def stop(self):
        """Signal the engine to stop."""
        logger.info("Trading engine stopping", user_id=str(self.user_id))
        self._stop_event.set()

    async def _tick(self):
        """Single tick of the trading loop."""
        # Check drawdown
        if await self.drawdown_guard.is_breached():
            logger.warning("Drawdown limit breached, stopping engine", user_id=str(self.user_id))
            await ws_manager.send_to_user(self.user_id, "bot_status_change", {
                "status": "stopped", "reason": "max_drawdown"
            })
            self._stop_event.set()
            return

        # Refresh balance
        if not await self.rate_limiter.acquire(5):
            return
        balance = await self.binance.get_futures_balance()
        await ws_manager.send_to_user(self.user_id, "balance_update", balance)

        # Evaluate each pair
        for symbol, feed in self._feeds.items():
            candles = feed.get_candles_df()
            order_book = feed.get_order_book()

            if candles.empty:
                continue

            # Monitor open positions
            if symbol in self._open_positions:
                await self._monitor_position(symbol, candles, balance)
                continue

            # Check cooldown
            if self._last_trade_time:
                cooldown = self.settings.get("cooldown_seconds", 30)
                elapsed = (datetime.now(timezone.utc) - self._last_trade_time).total_seconds()
                if elapsed < cooldown:
                    continue

            # Check max positions
            max_positions = self.settings.get("max_open_positions", 3)
            if len(self._open_positions) >= max_positions:
                continue

            # Evaluate strategy
            signal = self.strategy.evaluate(candles, order_book)

            if signal != Signal.HOLD:
                await self._execute_signal(symbol, signal, candles, balance)

    async def _execute_signal(self, symbol: str, signal: Signal, candles, balance: dict):
        """Execute a trading signal."""
        if not await self.rate_limiter.acquire(10):
            return

        side = "LONG" if signal == Signal.LONG else "SHORT"
        entry_price = float(candles["close"].iloc[-1])
        leverage = get_effective_leverage(self.settings.get("max_leverage", 5))

        try:
            result = await self.order_manager.open_position(
                symbol=symbol,
                side=side,
                balance=balance["available"],
                position_size_pct=self.settings.get("position_size_pct", 5.0),
                leverage=leverage,
                entry_price=entry_price,
                stop_loss_pct=self.settings.get("stop_loss_pct", 1.0),
                take_profit_pct=self.settings.get("take_profit_pct", 2.0),
            )

            self._open_positions[symbol] = {
                "symbol": symbol,
                "side": side,
                "entry_price": entry_price,
                "quantity": result["quantity"],
                "leverage": leverage,
                "stop_loss": result["stop_loss"],
                "take_profit": result["take_profit"],
                "opened_at": datetime.now(timezone.utc),
            }
            self._last_trade_time = datetime.now(timezone.utc)

            # Notify frontend
            await ws_manager.send_to_user(self.user_id, "trade_executed", {
                "symbol": symbol,
                "side": side,
                "entry_price": entry_price,
                "quantity": result["quantity"],
                "type": "OPEN",
            })

            logger.info("Trade opened", symbol=symbol, side=side, price=entry_price)

        except Exception as e:
            logger.error("Failed to execute signal", error=str(e), symbol=symbol)

    async def _monitor_position(self, symbol: str, candles, balance: dict):
        """Monitor an open position for trailing stop and time-based exit."""
        pos = self._open_positions[symbol]
        current_price = float(candles["close"].iloc[-1])
        side = pos["side"]

        # Calculate unrealized PnL
        if side == "LONG":
            pnl = (current_price - pos["entry_price"]) * pos["quantity"]
        else:
            pnl = (pos["entry_price"] - current_price) * pos["quantity"]

        # Send position update
        await ws_manager.send_to_user(self.user_id, "position_update", {
            "symbol": symbol,
            "side": side,
            "unrealized_pnl": pnl,
            "current_price": current_price,
        })

        # Check trailing stop (move SL to breakeven)
        if should_move_to_breakeven(pos["entry_price"], current_price, pos["take_profit"], side):
            # Update SL on exchange
            try:
                if not await self.rate_limiter.acquire(5):
                    return
                await self.binance.cancel_all_orders(symbol)
                await self.binance.place_stop_loss(
                    symbol, "BUY" if side == "LONG" else "SELL",
                    pos["entry_price"], pos["quantity"]
                )
                # Re-place TP
                await self.binance.place_take_profit(
                    symbol, "BUY" if side == "LONG" else "SELL",
                    pos["take_profit"], pos["quantity"]
                )
            except Exception as e:
                logger.error("Failed to update trailing stop", error=str(e))

        # Time-based exit: >5min with <0.1% profit
        elapsed = (datetime.now(timezone.utc) - pos["opened_at"]).total_seconds()
        pnl_pct = abs(pnl / (pos["entry_price"] * pos["quantity"])) * 100
        if elapsed > 300 and pnl_pct < 0.1:
            try:
                await self.order_manager.close_position(symbol, side, pos["quantity"])
                await self.drawdown_guard.record_pnl(pnl)
                del self._open_positions[symbol]
                logger.info("Time-based exit", symbol=symbol, pnl=pnl, elapsed=elapsed)
            except Exception as e:
                logger.error("Failed time-based exit", error=str(e))

    async def _cleanup(self):
        """Clean up resources."""
        for feed in self._feeds.values():
            await feed.stop()
        self._feeds.clear()
        logger.info("Engine cleanup complete", user_id=str(self.user_id))
