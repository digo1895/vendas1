import { create } from "zustand";
import type { Position } from "@/types/api";

interface PositionsState {
  positions: Position[];
  setPositions: (positions: Position[]) => void;
  updatePosition: (symbol: string, data: Partial<Position>) => void;
  removePosition: (symbol: string) => void;
}

export const usePositionsStore = create<PositionsState>((set) => ({
  positions: [],
  setPositions: (positions) => set({ positions }),
  updatePosition: (symbol, data) =>
    set((state) => ({
      positions: state.positions.map((p) =>
        p.symbol === symbol ? { ...p, ...data } : p
      ),
    })),
  removePosition: (symbol) =>
    set((state) => ({
      positions: state.positions.filter((p) => p.symbol !== symbol),
    })),
}));
