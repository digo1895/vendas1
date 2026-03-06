def calculate_stop_loss(entry_price: float, side: str, stop_loss_pct: float) -> float:
    """Calculate stop loss price based on percentage."""
    if side == "LONG":
        return entry_price * (1 - stop_loss_pct / 100)
    else:  # SHORT
        return entry_price * (1 + stop_loss_pct / 100)


def calculate_take_profit(entry_price: float, side: str, take_profit_pct: float) -> float:
    """Calculate take profit price based on percentage."""
    if side == "LONG":
        return entry_price * (1 + take_profit_pct / 100)
    else:  # SHORT
        return entry_price * (1 - take_profit_pct / 100)


def should_move_to_breakeven(
    entry_price: float, current_price: float, take_profit_price: float, side: str
) -> bool:
    """
    Trailing stop: move SL to breakeven when price reaches 50% of TP distance.
    """
    tp_distance = abs(take_profit_price - entry_price)
    if side == "LONG":
        current_distance = current_price - entry_price
    else:
        current_distance = entry_price - current_price

    return current_distance >= tp_distance * 0.5
