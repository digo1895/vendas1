"use client";

import { useEffect, useState } from "react";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import api from "@/lib/api";
import { formatCurrency, formatDuration, formatPnl } from "@/lib/formatters";
import type { Trade, TradeListResponse } from "@/types/api";

export default function HistoryPage() {
  const [trades, setTrades] = useState<Trade[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [symbol, setSymbol] = useState("");
  const [loading, setLoading] = useState(true);
  const limit = 20;

  const fetchTrades = async () => {
    setLoading(true);
    try {
      const params: Record<string, string | number> = { page, limit };
      if (symbol) params.symbol = symbol;
      const { data } = await api.get<TradeListResponse>("/trades", { params });
      setTrades(data.trades);
      setTotal(data.total);
    } catch {
      // ignore
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTrades();
  }, [page, symbol]);

  const totalPages = Math.ceil(total / limit);

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">Historico de Trades</h1>

      {/* Filters */}
      <div className="flex gap-4 items-center">
        <Input
          placeholder="Filtrar por par (ex: BTCUSDT)"
          value={symbol}
          onChange={(e) => {
            setSymbol(e.target.value.toUpperCase());
            setPage(1);
          }}
          className="max-w-xs"
        />
        <span className="text-sm text-muted-foreground">
          {total} trades no total
        </span>
      </div>

      <Card>
        <CardContent className="p-0">
          {loading ? (
            <div className="p-8 text-center text-muted-foreground">Carregando...</div>
          ) : trades.length === 0 ? (
            <div className="p-8 text-center text-muted-foreground">Nenhum trade encontrado</div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Par</TableHead>
                  <TableHead>Lado</TableHead>
                  <TableHead>Tipo</TableHead>
                  <TableHead>Entrada</TableHead>
                  <TableHead>Saida</TableHead>
                  <TableHead>Quantidade</TableHead>
                  <TableHead>Alavancagem</TableHead>
                  <TableHead>PnL</TableHead>
                  <TableHead>Duracao</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {trades.map((trade) => (
                  <TableRow key={trade.id}>
                    <TableCell className="font-medium">{trade.symbol}</TableCell>
                    <TableCell>
                      <Badge variant={trade.side === "BUY" ? "profit" : "loss"}>{trade.side}</Badge>
                    </TableCell>
                    <TableCell>{trade.trade_type}</TableCell>
                    <TableCell>{trade.entry_price ? formatCurrency(trade.entry_price) : "--"}</TableCell>
                    <TableCell>{trade.exit_price ? formatCurrency(trade.exit_price) : "--"}</TableCell>
                    <TableCell>{trade.quantity.toFixed(6)}</TableCell>
                    <TableCell>{trade.leverage}x</TableCell>
                    <TableCell className={trade.realized_pnl && trade.realized_pnl >= 0 ? "text-green-400" : "text-red-400"}>
                      {trade.realized_pnl != null ? formatPnl(trade.realized_pnl) : "--"}
                    </TableCell>
                    <TableCell>
                      {trade.duration_seconds ? formatDuration(trade.duration_seconds) : "--"}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex justify-center gap-2">
          <Button
            variant="outline"
            size="sm"
            disabled={page <= 1}
            onClick={() => setPage((p) => p - 1)}
          >
            Anterior
          </Button>
          <span className="flex items-center text-sm text-muted-foreground">
            Pagina {page} de {totalPages}
          </span>
          <Button
            variant="outline"
            size="sm"
            disabled={page >= totalPages}
            onClick={() => setPage((p) => p + 1)}
          >
            Proxima
          </Button>
        </div>
      )}
    </div>
  );
}
