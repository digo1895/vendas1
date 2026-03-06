import { create } from "zustand";

import api from "@/lib/api";
import { clearTokens, setTokens } from "@/lib/auth";
import type { User } from "@/types/api";

interface AuthState {
  user: User | null;
  isLoading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string, fullName?: string) => Promise<void>;
  logout: () => void;
  fetchUser: () => Promise<void>;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  isLoading: false,

  login: async (email, password) => {
    const { data } = await api.post("/auth/login", { email, password });
    setTokens(data.access_token, data.refresh_token);
    const { data: user } = await api.get("/users/me");
    set({ user });
  },

  register: async (email, password, fullName) => {
    await api.post("/auth/register", {
      email,
      password,
      full_name: fullName || null,
    });
  },

  logout: () => {
    clearTokens();
    set({ user: null });
  },

  fetchUser: async () => {
    try {
      set({ isLoading: true });
      const { data } = await api.get("/users/me");
      set({ user: data });
    } catch {
      clearTokens();
      set({ user: null });
    } finally {
      set({ isLoading: false });
    }
  },
}));
