import pandas as pd


def rate_of_change(closes: pd.Series, period: int = 10) -> float:
    """Calculate rate of change (ROC) as percentage."""
    if len(closes) < period + 1:
        return 0.0
    current = closes.iloc[-1]
    past = closes.iloc[-(period + 1)]
    if past == 0:
        return 0.0
    return float((current - past) / past * 100)
