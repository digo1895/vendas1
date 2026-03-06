import Link from "next/link";
import { BarChart3, Bot, LineChart, Shield } from "lucide-react";
import { Button } from "@/components/ui/button";

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b border-border">
        <div className="container mx-auto flex items-center justify-between h-16 px-6">
          <div className="flex items-center gap-2">
            <LineChart className="h-8 w-8 text-primary" />
            <span className="text-xl font-bold">Vendas1</span>
          </div>
          <div className="flex items-center gap-4">
            <Link href="/login">
              <Button variant="ghost">Entrar</Button>
            </Link>
            <Link href="/register">
              <Button>Comece Agora</Button>
            </Link>
          </div>
        </div>
      </header>

      {/* Hero */}
      <section className="container mx-auto px-6 py-24 text-center">
        <h1 className="text-5xl font-bold tracking-tight mb-6">
          Automatize seu Trading de
          <span className="text-primary"> Futuros na Binance</span>
        </h1>
        <p className="text-xl text-muted-foreground max-w-2xl mx-auto mb-10">
          Estrategia de scalping inteligente que analisa RSI, MACD, volume e order book
          em tempo real para maximizar seus lucros com controle total de risco.
        </p>
        <div className="flex gap-4 justify-center">
          <Link href="/register">
            <Button size="lg" className="text-lg px-8">
              Criar Conta Gratis
            </Button>
          </Link>
          <Link href="/login">
            <Button size="lg" variant="outline" className="text-lg px-8">
              Ja tenho conta
            </Button>
          </Link>
        </div>
      </section>

      {/* Features */}
      <section className="container mx-auto px-6 py-16">
        <div className="grid md:grid-cols-3 gap-8">
          <div className="bg-card border border-border rounded-lg p-8">
            <Bot className="h-12 w-12 text-primary mb-4" />
            <h3 className="text-xl font-semibold mb-2">Bot Automatico</h3>
            <p className="text-muted-foreground">
              Scalping 24/7 com estrategia baseada em indicadores tecnicos e
              analise de order book. Ligue e deixe o bot trabalhar.
            </p>
          </div>
          <div className="bg-card border border-border rounded-lg p-8">
            <Shield className="h-12 w-12 text-primary mb-4" />
            <h3 className="text-xl font-semibold mb-2">Controle de Risco</h3>
            <p className="text-muted-foreground">
              Stop loss, take profit, limite de drawdown diario e controle de
              alavancagem. Sua banca protegida.
            </p>
          </div>
          <div className="bg-card border border-border rounded-lg p-8">
            <BarChart3 className="h-12 w-12 text-primary mb-4" />
            <h3 className="text-xl font-semibold mb-2">Dashboard Completo</h3>
            <p className="text-muted-foreground">
              Acompanhe PnL em tempo real, historico de trades, equity curve,
              win rate e muito mais.
            </p>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-border py-8">
        <div className="container mx-auto px-6 text-center text-muted-foreground text-sm">
          Vendas1 Trading Platform. Use por sua conta e risco.
          Trading de futuros envolve alto risco de perda.
        </div>
      </footer>
    </div>
  );
}
