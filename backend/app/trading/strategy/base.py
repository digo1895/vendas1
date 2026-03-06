from abc import ABC, abstractmethod
from enum import Enum

import pandas as pd


class Signal(Enum):
    LONG = "LONG"
    SHORT = "SHORT"
    HOLD = "HOLD"


class BaseStrategy(ABC):
    @abstractmethod
    def evaluate(
        self,
        candles: pd.DataFrame,
        order_book: dict,
    ) -> Signal:
        """Evaluate market data and return a trading signal."""
        ...
