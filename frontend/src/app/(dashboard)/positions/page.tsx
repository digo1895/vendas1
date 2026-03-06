"use client";

import { useEffect, useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { usePositionsStore } from "@/stores/positions-store";
import api from "@/lib/api";
import { formatCurrency, formatPnl } from "@/lib/formatters";
import type { Position } from "@/types/api";

export default function PositionsPage() {
  const { positions, setPositions } = usePositionsStore();
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get("/positions")
      .then(({ data }) => setPositions(data))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [setPositions]);

  const handleClose = async (symbol: string) => {
    if (!confirm(`Fechar posicao ${symbol}?`)) return;
    await api.post(`/positions/${symbol}/close`);
    setPositions(positions.filter((p) => p.symbol !== symbol));
  };

  const handleCloseAll = async () => {
    if (!confirm("Fechar TODAS as posicoes?")) return;
    await api.post("/positions/close-all");
    setPositions([]);
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold">Posicoes Abertas</h1>
        {positions.length > 0 && (
          <Button variant="destructive" onClick={handleCloseAll}>
            Fechar Todas
          </Button>
        )}
      </div>

      <Card>
        <CardContent className="p-0">
          {loading ? (
            <div className="p-8 text-center text-muted-foreground">Carregando...</div>
          ) : positions.length === 0 ? (
            <div className="p-8 text-center text-muted-foreground">
              Nenhuma posicao aberta no momento
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Par</TableHead>
                  <TableHead>Lado</TableHead>
                  <TableHead>Preco Entrada</TableHead>
                  <TableHead>Quantidade</TableHead>
                  <TableHead>Alavancagem</TableHead>
                  <TableHead>PnL</TableHead>
                  <TableHead>SL / TP</TableHead>
                  <TableHead></TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {positions.map((pos) => (
                  <TableRow key={pos.id}>
                    <TableCell className="font-medium">{pos.symbol}</TableCell>
                    <TableCell>
                      <Badge variant={pos.side === "LONG" ? "profit" : "loss"}>
                        {pos.side}
                      </Badge>
                    </TableCell>
                    <TableCell>{formatCurrency(pos.entry_price)}</TableCell>
                    <TableCell>{pos.quantity.toFixed(6)}</TableCell>
                    <TableCell>{pos.leverage}x</TableCell>
                    <TableCell className={pos.unrealized_pnl >= 0 ? "text-green-400" : "text-red-400"}>
                      {formatPnl(pos.unrealized_pnl)}
                    </TableCell>
                    <TableCell className="text-xs text-muted-foreground">
                      {pos.stop_loss_price ? formatCurrency(pos.stop_loss_price) : "--"} /{" "}
                      {pos.take_profit_price ? formatCurrency(pos.take_profit_price) : "--"}
                    </TableCell>
                    <TableCell>
                      <Button size="sm" variant="outline" onClick={() => handleClose(pos.symbol)}>
                        Fechar
                      </Button>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
