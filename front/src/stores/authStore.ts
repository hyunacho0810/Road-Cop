import { create } from "zustand"
import { persist } from "zustand/middleware"

interface Station {
  stationName: string
  address?: string | null
}

interface AuthState {
  accessToken: string | null
  refreshToken: string | null
  station: Station | null
  isAuthenticated: boolean

  // Actions
  login: (accessToken: string, refreshToken: string, station: Station) => void
  logout: (redirectTo?: string) => void
  updateAccessToken: (accessToken: string) => void
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      accessToken: null,
      refreshToken: null,
      station: null,
      isAuthenticated: false,

      // login action
      login: (accessToken, refreshToken, station) =>
        set({
          accessToken,
          refreshToken,
          station,
          isAuthenticated: true
        }),

      // logout action
      logout: (redirectTo) => {
        set({
          accessToken: null,
          refreshToken: null,
          station: null,
          isAuthenticated: false
        })
        if (redirectTo) {
          globalThis.location.href = redirectTo
        }
      },

      // update access token action
      updateAccessToken: (accessToken) => set({ accessToken })
    }),
    {
      name: "police-station",
      storage: {
        getItem: (name) => {
          const str = sessionStorage.getItem(name)
          return str ? JSON.parse(str) : null
        },
        setItem: (name, value) => {
          sessionStorage.setItem(name, JSON.stringify(value))
        },
        removeItem: (name) => {
          sessionStorage.removeItem(name)
        }
      }
    }
  )
)
