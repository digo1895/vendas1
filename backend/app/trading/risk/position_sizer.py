from app.config import settings


def calculate_position_size(
    balance: float,
    position_size_pct: float,
    leverage: int,
    entry_price: float,
) -> float:
    """
    Calculate position size in base currency units.

    Args:
        balance: Available USDT balance
        position_size_pct: Percentage of balance to risk (e.g., 5.0 = 5%)
        leverage: Leverage multiplier
        entry_price: Current price of the asset

    Returns:
        Quantity in base currency (e.g., BTC amount)
    """
    # Cap position size at safety limit
    effective_pct = min(position_size_pct, settings.max_position_size_pct_cap)

    margin = balance * (effective_pct / 100)
    notional = margin * leverage
    quantity = notional / entry_price

    return quantity
