import structlog
from binance import AsyncClient, BinanceSocketManager

logger = structlog.get_logger()


class BinanceClientWrapper:
    """Wrapper around python-binance for Futures operations."""

    def __init__(self, api_key: str, api_secret: str, testnet: bool = False):
        self.api_key = api_key
        self.api_secret = api_secret
        self.testnet = testnet
        self._client: AsyncClient | None = None
        self._bsm: BinanceSocketManager | None = None

    async def connect(self):
        self._client = await AsyncClient.create(
            api_key=self.api_key,
            api_secret=self.api_secret,
            testnet=self.testnet,
        )
        self._bsm = BinanceSocketManager(self._client)
        logger.info("Binance client connected", testnet=self.testnet)

    async def disconnect(self):
        if self._client:
            await self._client.close_connection()
            logger.info("Binance client disconnected")

    @property
    def client(self) -> AsyncClient:
        if not self._client:
            raise RuntimeError("Binance client not connected")
        return self._client

    async def get_futures_balance(self) -> dict:
        """Get futures account balance."""
        account = await self.client.futures_account()
        return {
            "total": float(account["totalWalletBalance"]),
            "available": float(account["availableBalance"]),
            "unrealized_pnl": float(account["totalUnrealizedProfit"]),
        }

    async def get_futures_positions(self) -> list[dict]:
        """Get all open futures positions."""
        account = await self.client.futures_account()
        positions = []
        for pos in account.get("positions", []):
            qty = float(pos["positionAmt"])
            if qty != 0:
                positions.append({
                    "symbol": pos["symbol"],
                    "side": "LONG" if qty > 0 else "SHORT",
                    "quantity": abs(qty),
                    "entry_price": float(pos["entryPrice"]),
                    "unrealized_pnl": float(pos["unrealizedProfit"]),
                    "leverage": int(pos["leverage"]),
                    "margin_type": pos.get("marginType", "ISOLATED").upper(),
                })
        return positions

    async def place_market_order(
        self, symbol: str, side: str, quantity: float, leverage: int
    ) -> dict:
        """Place a futures market order."""
        # Set leverage first
        await self.client.futures_change_leverage(symbol=symbol, leverage=leverage)

        order = await self.client.futures_create_order(
            symbol=symbol,
            side=side,
            type="MARKET",
            quantity=round(quantity, 6),
        )
        logger.info("Market order placed", symbol=symbol, side=side, quantity=quantity, order_id=order["orderId"])
        return order

    async def place_stop_loss(self, symbol: str, side: str, stop_price: float, quantity: float) -> dict:
        """Place a stop-market order (for stop loss)."""
        close_side = "SELL" if side == "BUY" else "BUY"
        order = await self.client.futures_create_order(
            symbol=symbol,
            side=close_side,
            type="STOP_MARKET",
            stopPrice=round(stop_price, 2),
            closePosition=True,
        )
        return order

    async def place_take_profit(self, symbol: str, side: str, stop_price: float, quantity: float) -> dict:
        """Place a take-profit market order."""
        close_side = "SELL" if side == "BUY" else "BUY"
        order = await self.client.futures_create_order(
            symbol=symbol,
            side=close_side,
            type="TAKE_PROFIT_MARKET",
            stopPrice=round(stop_price, 2),
            closePosition=True,
        )
        return order

    async def cancel_all_orders(self, symbol: str) -> None:
        """Cancel all open orders for a symbol."""
        await self.client.futures_cancel_all_open_orders(symbol=symbol)

    async def get_klines(self, symbol: str, interval: str = "1m", limit: int = 100) -> list:
        """Get historical klines/candlestick data."""
        return await self.client.futures_klines(symbol=symbol, interval=interval, limit=limit)

    async def get_order_book(self, symbol: str, limit: int = 20) -> dict:
        """Get order book depth."""
        depth = await self.client.futures_order_book(symbol=symbol, limit=limit)
        return {
            "bids": [[float(p), float(q)] for p, q in depth["bids"]],
            "asks": [[float(p), float(q)] for p, q in depth["asks"]],
        }

    async def validate_key(self) -> dict:
        """Validate API key permissions."""
        try:
            account = await self.client.futures_account()
            return {"valid": True, "can_trade": account.get("canTrade", False)}
        except Exception as e:
            return {"valid": False, "error": str(e)}
