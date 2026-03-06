from app.config import settings


def get_effective_leverage(user_leverage: int) -> int:
    """Apply safety cap to user-configured leverage."""
    return min(user_leverage, settings.max_leverage_cap)
