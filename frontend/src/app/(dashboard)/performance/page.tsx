"use client";

import { useEffect, useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import api from "@/lib/api";
import { formatCurrency, formatDuration, formatPercent, formatPnl } from "@/lib/formatters";
import type { PerformanceSummary } from "@/types/api";

export default function PerformancePage() {
  const [summary, setSummary] = useState<PerformanceSummary | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get("/performance/summary")
      .then(({ data }) => setSummary(data))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return <div className="text-muted-foreground">Carregando...</div>;
  }

  if (!summary || summary.total_trades === 0) {
    return (
      <div className="space-y-4 lg:space-y-6">
        <h1 className="text-2xl lg:text-3xl font-bold">Performance</h1>
        <Card>
          <CardContent className="p-6 lg:p-8 text-center text-muted-foreground">
            Nenhum trade finalizado ainda. Inicie o bot para gerar dados de performance.
          </CardContent>
        </Card>
      </div>
    );
  }

  const metrics = [
    { label: "PnL Total", value: formatPnl(summary.total_pnl), color: summary.total_pnl >= 0 },
    { label: "Total de Trades", value: summary.total_trades.toString() },
    { label: "Win Rate", value: `${summary.win_rate.toFixed(1)}%` },
    { label: "Profit Factor", value: summary.profit_factor.toFixed(2) },
    { label: "Sharpe Ratio", value: summary.sharpe_ratio?.toFixed(2) || "N/A" },
    { label: "Max Drawdown", value: formatCurrency(summary.max_drawdown) },
    { label: "Melhor Trade", value: summary.best_trade_pnl ? formatPnl(summary.best_trade_pnl) : "N/A" },
    { label: "Pior Trade", value: summary.worst_trade_pnl ? formatPnl(summary.worst_trade_pnl) : "N/A" },
    {
      label: "Duracao Media",
      value: summary.avg_trade_duration_seconds
        ? formatDuration(summary.avg_trade_duration_seconds)
        : "N/A",
    },
  ];

  return (
    <div className="space-y-4 lg:space-y-6">
      <h1 className="text-2xl lg:text-3xl font-bold">Performance</h1>

      {/* Metrics Grid */}
      <div className="grid gap-3 grid-cols-2 md:grid-cols-3">
        {metrics.map((m) => (
          <Card key={m.label}>
            <CardHeader className="pb-1 p-3 lg:p-6 lg:pb-2">
              <CardTitle className="text-xs lg:text-sm font-medium text-muted-foreground">{m.label}</CardTitle>
            </CardHeader>
            <CardContent className="p-3 pt-0 lg:p-6 lg:pt-0">
              <div className="text-base lg:text-2xl font-bold">{m.value}</div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Chart placeholders */}
      <div className="grid gap-3 lg:gap-4 lg:grid-cols-2">
        <Card>
          <CardHeader className="p-3 lg:p-6">
            <CardTitle className="text-base lg:text-lg">Equity Curve</CardTitle>
          </CardHeader>
          <CardContent className="p-3 pt-0 lg:p-6 lg:pt-0">
            <div className="h-40 lg:h-48 flex items-center justify-center text-muted-foreground text-sm">
              Grafico de equity curve
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="p-3 lg:p-6">
            <CardTitle className="text-base lg:text-lg">PnL Diario</CardTitle>
          </CardHeader>
          <CardContent className="p-3 pt-0 lg:p-6 lg:pt-0">
            <div className="h-40 lg:h-48 flex items-center justify-center text-muted-foreground text-sm">
              Grafico de barras PnL diario
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
