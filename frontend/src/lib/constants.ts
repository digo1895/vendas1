export const TRADING_PAIRS = [
  "BTCUSDT",
  "ETHUSDT",
  "BNBUSDT",
  "SOLUSDT",
  "XRPUSDT",
  "DOGEUSDT",
  "ADAUSDT",
  "AVAXUSDT",
  "DOTUSDT",
  "MATICUSDT",
  "LINKUSDT",
  "ATOMUSDT",
  "LTCUSDT",
  "NEARUSDT",
  "APTUSDT",
] as const;

export const DEFAULT_RISK_SETTINGS = {
  max_leverage: 5,
  stop_loss_pct: 1.0,
  take_profit_pct: 2.0,
  max_drawdown_pct: 10.0,
  max_open_positions: 3,
  position_size_pct: 5.0,
  cooldown_seconds: 30,
};
