import structlog
import pandas as pd

from app.trading.indicators.macd import compute_macd, is_histogram_turning_bearish, is_histogram_turning_bullish
from app.trading.indicators.order_book import order_book_imbalance, spread_percentage
from app.trading.indicators.rsi import compute_rsi, is_overbought_turning_down, is_oversold_turning_up
from app.trading.indicators.volume_profile import volume_ratio
from app.trading.strategy.base import BaseStrategy, Signal

logger = structlog.get_logger()


class ScalpingStrategy(BaseStrategy):
    """
    Scalping strategy for Binance Futures.

    LONG when ALL conditions met:
    - RSI < 35 and turning up
    - MACD histogram negative but increasing
    - Order book imbalance > +0.15 (buy pressure)
    - Volume ratio > 1.5 (above average)
    - Spread < 0.05%

    SHORT when ALL conditions met (inverse):
    - RSI > 65 and turning down
    - MACD histogram positive but decreasing
    - Order book imbalance < -0.15 (sell pressure)
    - Volume ratio > 1.5
    - Spread < 0.05%
    """

    def __init__(
        self,
        rsi_period: int = 14,
        rsi_oversold: float = 35,
        rsi_overbought: float = 65,
        imbalance_threshold: float = 0.15,
        volume_threshold: float = 1.5,
        max_spread_pct: float = 0.05,
    ):
        self.rsi_period = rsi_period
        self.rsi_oversold = rsi_oversold
        self.rsi_overbought = rsi_overbought
        self.imbalance_threshold = imbalance_threshold
        self.volume_threshold = volume_threshold
        self.max_spread_pct = max_spread_pct

    def evaluate(self, candles: pd.DataFrame, order_book: dict) -> Signal:
        """
        Evaluate market conditions for scalping signal.

        candles: DataFrame with columns [open, high, low, close, volume]
        order_book: dict with keys 'bids', 'asks' (list of [price, qty])
        """
        if len(candles) < 30:
            return Signal.HOLD

        closes = candles["close"]
        volumes = candles["volume"]

        # Compute indicators
        rsi = compute_rsi(closes, self.rsi_period)
        macd = compute_macd(closes)
        histogram = macd["histogram"]
        vol_ratio = volume_ratio(volumes)

        # Order book analysis
        bids = order_book.get("bids", [])
        asks = order_book.get("asks", [])
        if not bids or not asks:
            return Signal.HOLD

        imbalance = order_book_imbalance(bids, asks)
        spread = spread_percentage(bids[0][0], asks[0][0])

        # Common conditions
        volume_ok = vol_ratio > self.volume_threshold
        spread_ok = spread < self.max_spread_pct

        if not volume_ok or not spread_ok:
            return Signal.HOLD

        # Check LONG
        rsi_long = is_oversold_turning_up(rsi, self.rsi_oversold)
        macd_long = is_histogram_turning_bullish(histogram)
        book_long = imbalance > self.imbalance_threshold

        if rsi_long and macd_long and book_long:
            logger.info(
                "LONG signal",
                rsi=float(rsi.iloc[-1]),
                histogram=float(histogram.iloc[-1]),
                imbalance=imbalance,
                volume_ratio=vol_ratio,
                spread=spread,
            )
            return Signal.LONG

        # Check SHORT
        rsi_short = is_overbought_turning_down(rsi, self.rsi_overbought)
        macd_short = is_histogram_turning_bearish(histogram)
        book_short = imbalance < -self.imbalance_threshold

        if rsi_short and macd_short and book_short:
            logger.info(
                "SHORT signal",
                rsi=float(rsi.iloc[-1]),
                histogram=float(histogram.iloc[-1]),
                imbalance=imbalance,
                volume_ratio=vol_ratio,
                spread=spread,
            )
            return Signal.SHORT

        return Signal.HOLD
