"use client";

import { useEffect, useState } from "react";
import { Key, Trash2 } from "lucide-react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import api from "@/lib/api";
import type { ApiKeyResponse } from "@/types/api";

export default function ApiKeysPage() {
  const [keys, setKeys] = useState<ApiKeyResponse[]>([]);
  const [apiKey, setApiKey] = useState("");
  const [apiSecret, setApiSecret] = useState("");
  const [label, setLabel] = useState("default");
  const [isTestnet, setIsTestnet] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const fetchKeys = async () => {
    const { data } = await api.get("/api-keys");
    setKeys(data);
  };

  useEffect(() => {
    fetchKeys();
  }, []);

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await api.post("/api-keys", {
        api_key: apiKey,
        api_secret: apiSecret,
        label,
        is_testnet: isTestnet,
      });
      setApiKey("");
      setApiSecret("");
      await fetchKeys();
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail;
      setError(msg || "Erro ao adicionar chave");
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id: string) => {
    if (!confirm("Remover esta chave API?")) return;
    await api.delete(`/api-keys/${id}`);
    await fetchKeys();
  };

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">API Keys</h1>

      {/* Current keys */}
      {keys.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Chaves Cadastradas</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            {keys.map((key) => (
              <div key={key.id} className="flex items-center justify-between p-3 rounded-md bg-secondary">
                <div className="flex items-center gap-3">
                  <Key className="h-5 w-5 text-muted-foreground" />
                  <div>
                    <div className="font-medium">{key.label}</div>
                    <div className="text-sm text-muted-foreground font-mono">{key.masked_key}</div>
                  </div>
                  {key.is_testnet && <Badge variant="outline">Testnet</Badge>}
                  <Badge variant={key.is_active ? "profit" : "secondary"}>
                    {key.is_active ? "Ativa" : "Inativa"}
                  </Badge>
                </div>
                <Button variant="ghost" size="icon" onClick={() => handleDelete(key.id)}>
                  <Trash2 className="h-4 w-4 text-destructive" />
                </Button>
              </div>
            ))}
          </CardContent>
        </Card>
      )}

      {/* Add new key */}
      <Card>
        <CardHeader>
          <CardTitle>Adicionar Nova Chave</CardTitle>
          <CardDescription>
            Conecte sua conta Binance. Suas chaves sao encriptadas e nunca armazenadas em texto puro.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleAdd} className="space-y-4">
            {error && (
              <div className="bg-destructive/10 text-destructive text-sm rounded-md p-3">{error}</div>
            )}
            <div className="space-y-2">
              <label className="text-sm font-medium">API Key</label>
              <Input
                type="password"
                placeholder="Cole sua API Key da Binance"
                value={apiKey}
                onChange={(e) => setApiKey(e.target.value)}
                required
              />
            </div>
            <div className="space-y-2">
              <label className="text-sm font-medium">API Secret</label>
              <Input
                type="password"
                placeholder="Cole seu API Secret da Binance"
                value={apiSecret}
                onChange={(e) => setApiSecret(e.target.value)}
                required
              />
            </div>
            <div className="flex items-center gap-4">
              <div className="space-y-2 flex-1">
                <label className="text-sm font-medium">Label</label>
                <Input value={label} onChange={(e) => setLabel(e.target.value)} />
              </div>
              <div className="flex items-center gap-2 pt-6">
                <input
                  type="checkbox"
                  id="testnet"
                  checked={isTestnet}
                  onChange={(e) => setIsTestnet(e.target.checked)}
                  className="rounded"
                />
                <label htmlFor="testnet" className="text-sm">Testnet</label>
              </div>
            </div>
            <Button type="submit" disabled={loading}>
              {loading ? "Adicionando..." : "Adicionar Chave"}
            </Button>
          </form>
        </CardContent>
      </Card>

      {/* Security notice */}
      <Card className="border-yellow-500/30">
        <CardContent className="pt-6">
          <p className="text-sm text-muted-foreground">
            <strong>Seguranca:</strong> Recomendamos usar a Testnet para testar antes de operar com dinheiro real.
            Configure restricao de IP na Binance e habilite apenas permissoes de Futures.
            Nunca compartilhe suas chaves API.
          </p>
        </CardContent>
      </Card>
    </div>
  );
}
