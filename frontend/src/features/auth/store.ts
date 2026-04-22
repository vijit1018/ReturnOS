import { create } from "zustand";

import type { TokenResponse, User } from "../../api/types";

type AuthState = {
  token: string | null;
  user: User | null;
  setSession: (session: TokenResponse) => void;
  clearSession: () => void;
};

const storedToken = localStorage.getItem("returnos.token");
const storedUser = localStorage.getItem("returnos.user");

export const useAuthStore = create<AuthState>((set) => ({
  token: storedToken,
  user: storedUser ? (JSON.parse(storedUser) as User) : null,
  setSession: (session) => {
    localStorage.setItem("returnos.token", session.access_token);
    localStorage.setItem("returnos.user", JSON.stringify(session.user));
    set({ token: session.access_token, user: session.user });
  },
  clearSession: () => {
    localStorage.removeItem("returnos.token");
    localStorage.removeItem("returnos.user");
    set({ token: null, user: null });
  },
}));
