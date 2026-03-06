import structlog

from app.trading.execution.binance_client import BinanceClientWrapper
from app.trading.risk.position_sizer import calculate_position_size
from app.trading.risk.stop_loss import calculate_stop_loss, calculate_take_profit

logger = structlog.get_logger()


class OrderManager:
    """Manages order placement and lifecycle."""

    def __init__(self, binance: BinanceClientWrapper):
        self.binance = binance

    async def open_position(
        self,
        symbol: str,
        side: str,
        balance: float,
        position_size_pct: float,
        leverage: int,
        entry_price: float,
        stop_loss_pct: float,
        take_profit_pct: float,
    ) -> dict:
        """
        Open a new position with stop loss and take profit.

        Returns order details dict.
        """
        quantity = calculate_position_size(balance, position_size_pct, leverage, entry_price)

        binance_side = "BUY" if side == "LONG" else "SELL"
        order = await self.binance.place_market_order(symbol, binance_side, quantity, leverage)

        # Calculate SL/TP prices
        sl_price = calculate_stop_loss(entry_price, side, stop_loss_pct)
        tp_price = calculate_take_profit(entry_price, side, take_profit_pct)

        # Place SL and TP orders
        try:
            await self.binance.place_stop_loss(symbol, binance_side, sl_price, quantity)
            await self.binance.place_take_profit(symbol, binance_side, tp_price, quantity)
        except Exception as e:
            logger.error("Failed to place SL/TP orders", error=str(e), symbol=symbol)

        logger.info(
            "Position opened",
            symbol=symbol,
            side=side,
            quantity=quantity,
            entry_price=entry_price,
            stop_loss=sl_price,
            take_profit=tp_price,
        )

        return {
            "order_id": order.get("orderId"),
            "symbol": symbol,
            "side": side,
            "quantity": quantity,
            "entry_price": entry_price,
            "stop_loss": sl_price,
            "take_profit": tp_price,
        }

    async def close_position(self, symbol: str, side: str, quantity: float) -> dict:
        """Close an existing position."""
        close_side = "SELL" if side == "LONG" else "BUY"

        # Cancel existing SL/TP orders first
        await self.binance.cancel_all_orders(symbol)

        order = await self.binance.place_market_order(symbol, close_side, quantity, 1)

        logger.info("Position closed", symbol=symbol, side=side, quantity=quantity)
        return order
