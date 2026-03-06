"use client";

import { useEffect, useState } from "react";
import { Activity, DollarSign, Percent, TrendingUp } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { useBotStore } from "@/stores/bot-store";
import api from "@/lib/api";
import { formatCurrency, formatPercent, formatPnl } from "@/lib/formatters";
import type { PerformanceSummary } from "@/types/api";

export default function DashboardPage() {
  const botStatus = useBotStore((s) => s.status);
  const [balance, setBalance] = useState<{ total: number; unrealized_pnl: number } | null>(null);
  const [summary, setSummary] = useState<PerformanceSummary | null>(null);

  useEffect(() => {
    api.get("/performance/summary").then(({ data }) => setSummary(data)).catch(() => {});
  }, []);

  return (
    <div className="space-y-4 lg:space-y-6">
      <h1 className="text-2xl lg:text-3xl font-bold">Dashboard</h1>

      {/* Stats Grid */}
      <div className="grid gap-3 grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2 p-3 lg:p-6 lg:pb-2">
            <CardTitle className="text-xs lg:text-sm font-medium">Saldo Total</CardTitle>
            <DollarSign className="h-4 w-4 text-muted-foreground hidden sm:block" />
          </CardHeader>
          <CardContent className="p-3 pt-0 lg:p-6 lg:pt-0">
            <div className="text-lg lg:text-2xl font-bold">
              {balance ? formatCurrency(balance.total) : "--"}
            </div>
            <p className="text-[10px] lg:text-xs text-muted-foreground">
              PnL: {balance ? formatPnl(balance.unrealized_pnl) : "--"}
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2 p-3 lg:p-6 lg:pb-2">
            <CardTitle className="text-xs lg:text-sm font-medium">PnL Total</CardTitle>
            <TrendingUp className="h-4 w-4 text-muted-foreground hidden sm:block" />
          </CardHeader>
          <CardContent className="p-3 pt-0 lg:p-6 lg:pt-0">
            <div className={`text-lg lg:text-2xl font-bold ${summary && summary.total_pnl >= 0 ? "text-green-400" : "text-red-400"}`}>
              {summary ? formatPnl(summary.total_pnl) : "--"}
            </div>
            <p className="text-[10px] lg:text-xs text-muted-foreground">
              {summary?.total_trades || 0} trades
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2 p-3 lg:p-6 lg:pb-2">
            <CardTitle className="text-xs lg:text-sm font-medium">Win Rate</CardTitle>
            <Percent className="h-4 w-4 text-muted-foreground hidden sm:block" />
          </CardHeader>
          <CardContent className="p-3 pt-0 lg:p-6 lg:pt-0">
            <div className="text-lg lg:text-2xl font-bold">
              {summary ? `${summary.win_rate.toFixed(1)}%` : "--"}
            </div>
            <p className="text-[10px] lg:text-xs text-muted-foreground">
              {summary?.winning_trades || 0}W / {summary?.losing_trades || 0}L
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2 p-3 lg:p-6 lg:pb-2">
            <CardTitle className="text-xs lg:text-sm font-medium">Status Bot</CardTitle>
            <Activity className="h-4 w-4 text-muted-foreground hidden sm:block" />
          </CardHeader>
          <CardContent className="p-3 pt-0 lg:p-6 lg:pt-0">
            <Badge
              variant={botStatus.status === "running" ? "profit" : botStatus.status === "error" ? "loss" : "secondary"}
              className="text-sm lg:text-lg px-2 lg:px-3 py-0.5 lg:py-1"
            >
              {botStatus.status === "running" ? "Rodando" : botStatus.status === "error" ? "Erro" : "Parado"}
            </Badge>
            <p className="text-[10px] lg:text-xs text-muted-foreground mt-1">
              {botStatus.trades_count} trades
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Chart placeholder */}
      <Card>
        <CardHeader className="p-3 lg:p-6">
          <CardTitle className="text-base lg:text-lg">Equity Curve</CardTitle>
        </CardHeader>
        <CardContent className="p-3 pt-0 lg:p-6 lg:pt-0">
          <div className="h-48 lg:h-64 flex items-center justify-center text-muted-foreground text-sm">
            {summary?.total_trades
              ? "Grafico de equity sera exibido aqui"
              : "Nenhum trade realizado ainda. Conecte sua API Key e inicie o bot para comecar."}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
