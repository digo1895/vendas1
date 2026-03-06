import pandas as pd


def volume_ratio(volumes: pd.Series, period: int = 20) -> float:
    """Current volume relative to SMA of volume. >1.5 = above-average activity."""
    if len(volumes) < period + 1:
        return 0.0
    sma = volumes.iloc[-(period + 1):-1].mean()
    if sma == 0:
        return 0.0
    return float(volumes.iloc[-1] / sma)
