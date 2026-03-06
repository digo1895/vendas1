"use client";

import { useEffect, useState } from "react";
import { Play, Square } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { useBotStore } from "@/stores/bot-store";
import api from "@/lib/api";
import { formatPnl } from "@/lib/formatters";

export default function BotPage() {
  const { status, setStatus } = useBotStore();
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    api.get("/bot/status").then(({ data }) => setStatus(data)).catch(() => {});
  }, [setStatus]);

  const handleStart = async () => {
    setLoading(true);
    try {
      const { data } = await api.post("/bot/start");
      setStatus(data);
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail;
      alert(msg || "Erro ao iniciar bot");
    } finally {
      setLoading(false);
    }
  };

  const handleStop = async () => {
    if (!confirm("Parar o bot? Posicoes abertas serao mantidas.")) return;
    setLoading(true);
    try {
      const { data } = await api.post("/bot/stop");
      setStatus(data);
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail;
      alert(msg || "Erro ao parar bot");
    } finally {
      setLoading(false);
    }
  };

  const isRunning = status.status === "running";

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">Controle do Bot</h1>

      {/* Main control */}
      <Card>
        <CardContent className="flex flex-col items-center justify-center py-12 space-y-6">
          <Badge
            variant={isRunning ? "profit" : status.status === "error" ? "loss" : "secondary"}
            className="text-xl px-6 py-2"
          >
            {isRunning ? "Bot Rodando" : status.status === "error" ? "Erro" : "Bot Parado"}
          </Badge>

          <Button
            size="lg"
            className={`h-20 w-20 rounded-full ${isRunning ? "bg-red-600 hover:bg-red-700" : "bg-green-600 hover:bg-green-700"}`}
            onClick={isRunning ? handleStop : handleStart}
            disabled={loading}
          >
            {isRunning ? (
              <Square className="h-8 w-8" />
            ) : (
              <Play className="h-8 w-8 ml-1" />
            )}
          </Button>

          <p className="text-sm text-muted-foreground">
            {isRunning ? "Clique para parar o bot" : "Clique para iniciar o bot"}
          </p>
        </CardContent>
      </Card>

      {/* Session stats */}
      <div className="grid gap-4 md:grid-cols-3">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Status</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-xl font-bold capitalize">{status.status}</div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Trades (sessao)</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-xl font-bold">{status.trades_count}</div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">PnL (sessao)</CardTitle>
          </CardHeader>
          <CardContent>
            <div className={`text-xl font-bold ${status.total_pnl >= 0 ? "text-green-400" : "text-red-400"}`}>
              {formatPnl(status.total_pnl)}
            </div>
          </CardContent>
        </Card>
      </div>

      {status.error_message && (
        <Card className="border-destructive">
          <CardHeader>
            <CardTitle className="text-destructive">Erro</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-sm">{status.error_message}</p>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
