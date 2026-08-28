"use client";

import { create } from "zustand";
import { persist } from "zustand/middleware";
import type { User } from "@/types";

interface AuthState {
  access: string | null;
  refresh: string | null;
  user: User | null;
  hydrated: boolean;
  setAuth: (access: string, refresh: string, user: User) => void;
  setUser: (user: User) => void;
  setAccess: (access: string) => void;
  logout: () => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      access: null,
      refresh: null,
      user: null,
      hydrated: false,
      setAuth: (access, refresh, user) => set({ access, refresh, user }),
      setUser: (user) => set({ user }),
      setAccess: (access) => set({ access }),
      logout: () => set({ access: null, refresh: null, user: null }),
    }),
    {
      name: "mathplatform-auth",
      onRehydrateStorage: () => (state) => {
        if (state) state.hydrated = true;
      },
    }
  )
);
