import { create } from "zustand";
import type { BotStatus } from "@/types/api";

interface BotState {
  status: BotStatus;
  setStatus: (status: BotStatus) => void;
}

export const useBotStore = create<BotState>((set) => ({
  status: {
    status: "stopped",
    session_id: null,
    started_at: null,
    trades_count: 0,
    total_pnl: 0,
    error_message: null,
  },
  setStatus: (status) => set({ status }),
}));
