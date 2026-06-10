import type { AuthResponse, User } from "@openfelt/shared";
import { create } from "zustand";

import { api, setCsrfToken } from "../lib/api";

type Status = "idle" | "loading" | "authed" | "anon";

interface AuthState {
  user: User | null;
  status: Status;
  /** Restore the session from the cookie on first load (idempotent). */
  init: () => Promise<void>;
  signIn: (email: string, password: string) => Promise<void>;
  register: (name: string, email: string, password: string) => Promise<void>;
  signOut: () => Promise<void>;
}

let initPromise: Promise<void> | null = null;

export const useAuth = create<AuthState>((set) => ({
  user: null,
  status: "idle",

  init: () => {
    if (initPromise) return initPromise;
    set({ status: "loading" });
    initPromise = (async () => {
      try {
        const user = await api.get<User>("/api/auth/me");
        const { csrf_token } = await api.get<{ csrf_token: string }>("/api/auth/csrf");
        setCsrfToken(csrf_token);
        set({ user, status: "authed" });
      } catch {
        setCsrfToken(null);
        set({ user: null, status: "anon" });
      }
    })();
    return initPromise;
  },

  signIn: async (email, password) => {
    const res = await api.post<AuthResponse>("/api/auth/login", { email, password });
    setCsrfToken(res.csrf_token);
    set({ user: res.user, status: "authed" });
  },

  register: async (name, email, password) => {
    const res = await api.post<AuthResponse>("/api/auth/register", { name, email, password });
    setCsrfToken(res.csrf_token);
    set({ user: res.user, status: "authed" });
  },

  signOut: async () => {
    try {
      await api.post("/api/auth/logout");
    } catch {
      // best-effort; clear local state regardless
    }
    setCsrfToken(null);
    set({ user: null, status: "anon" });
  },
}));
