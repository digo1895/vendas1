export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface User {
  id: string;
  email: string;
  full_name: string | null;
  is_active: boolean;
  is_verified: boolean;
  created_at: string;
}

export interface ApiKeyResponse {
  id: string;
  label: string;
  masked_key: string;
  is_testnet: boolean;
  is_active: boolean;
  permissions: Record<string, unknown> | null;
  last_validated: string | null;
  created_at: string;
}

export interface BotStatus {
  status: "running" | "stopped" | "error";
  session_id: string | null;
  started_at: string | null;
  trades_count: number;
  total_pnl: number;
  error_message: string | null;
}

export interface Position {
  id: string;
  symbol: string;
  side: "LONG" | "SHORT";
  entry_price: number;
  quantity: number;
  leverage: number;
  unrealized_pnl: number;
  liquidation_price: number | null;
  stop_loss_price: number | null;
  take_profit_price: number | null;
  margin_type: string;
  opened_at: string;
}

export interface Trade {
  id: string;
  symbol: string;
  side: string;
  trade_type: string;
  entry_price: number | null;
  exit_price: number | null;
  quantity: number;
  leverage: number;
  realized_pnl: number | null;
  commission: number;
  strategy: string;
  signal_reason: string | null;
  entry_time: string | null;
  exit_time: string | null;
  duration_seconds: number | null;
  created_at: string;
}

export interface TradeListResponse {
  trades: Trade[];
  total: number;
  page: number;
  limit: number;
}

export interface PerformanceSummary {
  total_pnl: number;
  total_trades: number;
  winning_trades: number;
  losing_trades: number;
  win_rate: number;
  profit_factor: number;
  sharpe_ratio: number | null;
  max_drawdown: number;
  avg_trade_duration_seconds: number | null;
  best_trade_pnl: number | null;
  worst_trade_pnl: number | null;
}

export interface EquityPoint {
  timestamp: string;
  equity: number;
}

export interface DailyPnl {
  date: string;
  pnl: number;
  trades_count: number;
}

export interface UserSettings {
  max_leverage: number;
  stop_loss_pct: number;
  take_profit_pct: number;
  max_drawdown_pct: number;
  max_open_positions: number;
  position_size_pct: number;
  trading_pairs: string[];
  bot_auto_start: boolean;
  cooldown_seconds: number;
}
