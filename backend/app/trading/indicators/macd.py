import pandas as pd
import ta


def compute_macd(closes: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> dict:
    """Compute MACD indicator and return line, signal, and histogram."""
    macd = ta.trend.MACD(close=closes, window_fast=fast, window_slow=slow, window_sign=signal)
    return {
        "macd_line": macd.macd(),
        "signal_line": macd.macd_signal(),
        "histogram": macd.macd_diff(),
    }


def is_histogram_turning_bullish(histogram: pd.Series) -> bool:
    """Histogram is negative but increasing (momentum turning bullish)."""
    if len(histogram) < 2:
        return False
    current = histogram.iloc[-1]
    previous = histogram.iloc[-2]
    return current < 0 and current > previous


def is_histogram_turning_bearish(histogram: pd.Series) -> bool:
    """Histogram is positive but decreasing (momentum turning bearish)."""
    if len(histogram) < 2:
        return False
    current = histogram.iloc[-1]
    previous = histogram.iloc[-2]
    return current > 0 and current < previous
