def order_book_imbalance(bids: list[list[float]], asks: list[list[float]], depth: int = 20) -> float:
    """
    Calculate order book imbalance.
    Returns value between -1 and +1.
    Positive = more buy pressure, Negative = more sell pressure.
    bids/asks format: [[price, quantity], ...]
    """
    bid_volume = sum(b[1] for b in bids[:depth])
    ask_volume = sum(a[1] for a in asks[:depth])
    total = bid_volume + ask_volume
    if total == 0:
        return 0.0
    return (bid_volume - ask_volume) / total


def spread_percentage(best_bid: float, best_ask: float) -> float:
    """Calculate spread as a percentage of the best bid price."""
    if best_bid == 0:
        return float("inf")
    return (best_ask - best_bid) / best_bid * 100
