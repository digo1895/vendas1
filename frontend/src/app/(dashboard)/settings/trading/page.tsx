"use client";

import { useEffect, useState } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import api from "@/lib/api";
import { TRADING_PAIRS } from "@/lib/constants";
import type { UserSettings } from "@/types/api";

export default function TradingSettingsPage() {
  const [settings, setSettings] = useState<UserSettings | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    api
      .get("/settings")
      .then(({ data }) => setSettings(data))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const togglePair = (pair: string) => {
    if (!settings) return;
    const pairs = settings.trading_pairs.includes(pair)
      ? settings.trading_pairs.filter((p) => p !== pair)
      : [...settings.trading_pairs, pair];
    setSettings({ ...settings, trading_pairs: pairs });
  };

  const handleSave = async () => {
    if (!settings) return;
    setSaving(true);
    try {
      await api.put("/settings/pairs", { trading_pairs: settings.trading_pairs });
      alert("Pares atualizados!");
    } catch {
      alert("Erro ao salvar");
    } finally {
      setSaving(false);
    }
  };

  if (loading || !settings) {
    return <div className="text-muted-foreground">Carregando...</div>;
  }

  return (
    <div className="space-y-4 lg:space-y-6">
      <h1 className="text-2xl lg:text-3xl font-bold">Pares de Trading</h1>

      <Card>
        <CardHeader className="p-3 lg:p-6">
          <CardTitle>Selecione os Pares</CardTitle>
          <CardDescription>
            Escolha quais pares o bot deve monitorar.
          </CardDescription>
        </CardHeader>
        <CardContent className="p-3 pt-0 lg:p-6 lg:pt-0">
          <div className="grid grid-cols-2 sm:flex sm:flex-wrap gap-2 mb-6">
            {TRADING_PAIRS.map((pair) => {
              const isSelected = settings.trading_pairs.includes(pair);
              return (
                <button
                  key={pair}
                  onClick={() => togglePair(pair)}
                  className={`px-3 py-2.5 rounded-md text-sm font-medium border transition-colors ${
                    isSelected
                      ? "bg-primary text-primary-foreground border-primary"
                      : "bg-secondary text-secondary-foreground border-border hover:bg-accent"
                  }`}
                >
                  {pair}
                </button>
              );
            })}
          </div>

          <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
            <span className="text-sm text-muted-foreground">
              {settings.trading_pairs.length} par(es) selecionado(s)
            </span>
            <Button onClick={handleSave} disabled={saving || settings.trading_pairs.length === 0} className="w-full sm:w-auto">
              {saving ? "Salvando..." : "Salvar Pares"}
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
