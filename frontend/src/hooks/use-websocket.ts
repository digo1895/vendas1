"use client";

import { useEffect } from "react";
import { getAccessToken } from "@/lib/auth";
import { wsClient } from "@/lib/websocket";
import { usePositionsStore } from "@/stores/positions-store";
import { useBotStore } from "@/stores/bot-store";

export function useWebSocket() {
  const updatePosition = usePositionsStore((s) => s.updatePosition);
  const setBotStatus = useBotStore((s) => s.setStatus);

  useEffect(() => {
    const token = getAccessToken();
    if (!token) return;

    wsClient.connect(token);

    const handlePositionUpdate = (data: unknown) => {
      const d = data as { symbol: string; unrealized_pnl: number };
      updatePosition(d.symbol, { unrealized_pnl: d.unrealized_pnl });
    };

    const handleBotStatus = (data: unknown) => {
      const d = data as { status: string };
      setBotStatus({ ...useBotStore.getState().status, status: d.status as "running" | "stopped" | "error" });
    };

    wsClient.on("position_update", handlePositionUpdate);
    wsClient.on("bot_status_change", handleBotStatus);

    return () => {
      wsClient.off("position_update", handlePositionUpdate);
      wsClient.off("bot_status_change", handleBotStatus);
      wsClient.disconnect();
    };
  }, [updatePosition, setBotStatus]);
}
