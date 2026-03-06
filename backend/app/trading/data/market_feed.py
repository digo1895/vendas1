import asyncio
from collections import deque

import pandas as pd
import structlog
from binance import AsyncClient, BinanceSocketManager

logger = structlog.get_logger()


class MarketFeed:
    """Manages Binance WebSocket streams for real-time market data."""

    def __init__(self, client: AsyncClient, symbol: str, max_candles: int = 200):
        self.client = client
        self.symbol = symbol.lower()
        self.max_candles = max_candles
        self.candles: deque = deque(maxlen=max_candles)
        self.order_book: dict = {"bids": [], "asks": []}
        self._running = False
        self._tasks: list[asyncio.Task] = []

    async def start(self):
        """Start market data streams."""
        self._running = True
        bsm = BinanceSocketManager(self.client)

        # Fetch initial klines
        klines = await self.client.futures_klines(
            symbol=self.symbol.upper(), interval="1m", limit=self.max_candles
        )
        for k in klines:
            self.candles.append({
                "open": float(k[1]),
                "high": float(k[2]),
                "low": float(k[3]),
                "close": float(k[4]),
                "volume": float(k[5]),
                "timestamp": k[0],
            })

        # Start WebSocket streams
        self._tasks.append(asyncio.create_task(self._kline_stream(bsm)))
        self._tasks.append(asyncio.create_task(self._depth_stream(bsm)))

        logger.info("Market feed started", symbol=self.symbol)

    async def stop(self):
        """Stop all streams."""
        self._running = False
        for task in self._tasks:
            task.cancel()
        self._tasks.clear()
        logger.info("Market feed stopped", symbol=self.symbol)

    async def _kline_stream(self, bsm: BinanceSocketManager):
        async with bsm.kline_futures_socket(self.symbol) as stream:
            while self._running:
                msg = await stream.recv()
                if msg.get("e") == "kline":
                    k = msg["k"]
                    candle = {
                        "open": float(k["o"]),
                        "high": float(k["h"]),
                        "low": float(k["l"]),
                        "close": float(k["c"]),
                        "volume": float(k["v"]),
                        "timestamp": k["t"],
                    }
                    if k["x"]:  # Candle is closed
                        self.candles.append(candle)
                    elif self.candles:
                        # Update current (open) candle
                        self.candles[-1] = candle

    async def _depth_stream(self, bsm: BinanceSocketManager):
        async with bsm.depth_socket(self.symbol, futures=True) as stream:
            while self._running:
                msg = await stream.recv()
                if "b" in msg and "a" in msg:
                    self.order_book = {
                        "bids": [[float(p), float(q)] for p, q in msg["b"][:20]],
                        "asks": [[float(p), float(q)] for p, q in msg["a"][:20]],
                    }

    def get_candles_df(self) -> pd.DataFrame:
        """Get candles as a pandas DataFrame."""
        if not self.candles:
            return pd.DataFrame(columns=["open", "high", "low", "close", "volume"])
        return pd.DataFrame(list(self.candles))

    def get_order_book(self) -> dict:
        """Get current order book snapshot."""
        return self.order_book
