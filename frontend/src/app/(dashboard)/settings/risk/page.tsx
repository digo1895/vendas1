"use client";

import { useEffect, useState } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import api from "@/lib/api";
import type { UserSettings } from "@/types/api";
import { DEFAULT_RISK_SETTINGS } from "@/lib/constants";

export default function RiskSettingsPage() {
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

  const handleSave = async () => {
    if (!settings) return;
    setSaving(true);
    try {
      await api.put("/settings/risk", {
        max_leverage: settings.max_leverage,
        stop_loss_pct: settings.stop_loss_pct,
        take_profit_pct: settings.take_profit_pct,
        max_drawdown_pct: settings.max_drawdown_pct,
        max_open_positions: settings.max_open_positions,
        position_size_pct: settings.position_size_pct,
        cooldown_seconds: settings.cooldown_seconds,
      });
      alert("Configuracoes salvas!");
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail;
      alert(msg || "Erro ao salvar");
    } finally {
      setSaving(false);
    }
  };

  const handleReset = () => {
    if (!settings) return;
    setSettings({ ...settings, ...DEFAULT_RISK_SETTINGS });
  };

  if (loading || !settings) {
    return <div className="text-muted-foreground">Carregando...</div>;
  }

  const fields = [
    { key: "max_leverage", label: "Alavancagem Maxima", min: 1, max: 20, step: 1, suffix: "x", tooltip: "Quanto maior a alavancagem, maior o risco e o retorno potencial" },
    { key: "stop_loss_pct", label: "Stop Loss (%)", min: 0.5, max: 5, step: 0.1, suffix: "%", tooltip: "Percentual maximo de perda antes de fechar a posicao" },
    { key: "take_profit_pct", label: "Take Profit (%)", min: 0.5, max: 10, step: 0.1, suffix: "%", tooltip: "Percentual de lucro alvo para fechar a posicao" },
    { key: "max_drawdown_pct", label: "Drawdown Max Diario (%)", min: 5, max: 25, step: 1, suffix: "%", tooltip: "Bot para automaticamente se a perda diaria ultrapassar este valor" },
    { key: "max_open_positions", label: "Posicoes Maximas", min: 1, max: 10, step: 1, suffix: "", tooltip: "Numero maximo de posicoes simultaneas" },
    { key: "position_size_pct", label: "Tamanho Posicao (%)", min: 1, max: 20, step: 0.5, suffix: "%", tooltip: "Percentual do saldo usado em cada trade" },
    { key: "cooldown_seconds", label: "Cooldown (s)", min: 5, max: 300, step: 5, suffix: "s", tooltip: "Tempo minimo entre trades consecutivos" },
  ] as const;

  return (
    <div className="space-y-4 lg:space-y-6">
      <h1 className="text-2xl lg:text-3xl font-bold">Configuracoes de Risco</h1>

      <Card>
        <CardHeader className="p-3 lg:p-6">
          <CardTitle>Parametros de Risco</CardTitle>
          <CardDescription>
            Configure os parametros de risco do bot.
          </CardDescription>
        </CardHeader>
        <CardContent className="p-3 pt-0 lg:p-6 lg:pt-0 space-y-5 lg:space-y-6">
          {fields.map((field) => (
            <div key={field.key} className="space-y-1.5">
              <div className="flex items-center justify-between">
                <label className="text-sm font-medium">{field.label}</label>
                <span className="text-sm font-mono text-primary">
                  {(settings as unknown as Record<string, number>)[field.key]}{field.suffix}
                </span>
              </div>
              <input
                type="range"
                min={field.min}
                max={field.max}
                step={field.step}
                value={(settings as unknown as Record<string, number>)[field.key]}
                onChange={(e) =>
                  setSettings({ ...settings, [field.key]: parseFloat(e.target.value) })
                }
                className="w-full accent-primary"
              />
              <p className="text-xs text-muted-foreground">{field.tooltip}</p>
            </div>
          ))}

          <div className="flex flex-col sm:flex-row gap-3 pt-2">
            <Button onClick={handleSave} disabled={saving} className="w-full sm:w-auto">
              {saving ? "Salvando..." : "Salvar Configuracoes"}
            </Button>
            <Button variant="outline" onClick={handleReset} className="w-full sm:w-auto">
              Restaurar Padrao
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
