import pandas as pd
import ta


def compute_rsi(closes: pd.Series, period: int = 14) -> pd.Series:
    """Compute RSI indicator."""
    return ta.momentum.RSIIndicator(close=closes, window=period).rsi()


def is_oversold_turning_up(rsi_series: pd.Series, threshold: float = 35) -> bool:
    """Check if RSI is below threshold and turning upward."""
    if len(rsi_series) < 2:
        return False
    current = rsi_series.iloc[-1]
    previous = rsi_series.iloc[-2]
    return current < threshold and current > previous


def is_overbought_turning_down(rsi_series: pd.Series, threshold: float = 65) -> bool:
    """Check if RSI is above threshold and turning downward."""
    if len(rsi_series) < 2:
        return False
    current = rsi_series.iloc[-1]
    previous = rsi_series.iloc[-2]
    return current > threshold and current < previous
