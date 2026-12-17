import { create } from "zustand"
import { persist, createJSONStorage } from "zustand/middleware"
import type { AuthState } from "../types"

const TOKEN_KEY = "hire_sense_token"
const USER_KEY = "hire_sense_user"

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      token: null,
      isAuthenticated: false,
      isLoading: false,

      setAuth: (user, token) => {
        if (token) {
          localStorage.setItem(TOKEN_KEY, token)
        }
        if (user) {
          localStorage.setItem(USER_KEY, JSON.stringify(user))
        }
        set({ user, token, isAuthenticated: true, isLoading: false })
      },

      login: (token) => {
        if (token) {
          localStorage.setItem(TOKEN_KEY, token)
        }
        set({ token, isAuthenticated: true, isLoading: false })
      },

      setUser: (user) => {
        if (user) {
          localStorage.setItem(USER_KEY, JSON.stringify(user))
        }
        set({ user, isAuthenticated: true })
      },

      logout: () => {
        localStorage.removeItem(TOKEN_KEY)
        localStorage.removeItem(USER_KEY)
        set({ user: null, token: null, isAuthenticated: false, isLoading: false })
      },
    }),
    {
      name: "hire_sense_auth",
      storage: createJSONStorage(() => localStorage),
      partialize: (state) => ({ token: state.token, user: state.user }),
      onRehydrateStorage: () => (state) => {
        // After hydration, a stored token is sufficient for authentication.
        // User data may be populated lazily via /users/me.
        if (state) {
          state.isAuthenticated = Boolean(state.token)
        }
      },
    }
  )
)

// Helper used by non-React code (services) to read the current token.
export const getStoredToken = (): string | null =>
  typeof localStorage !== "undefined" ? localStorage.getItem(TOKEN_KEY) : null
