import { create } from 'zustand'

interface AuthState {
    user: null
    isAuthenticated: false
    isLoading: false
    login: (user: null) => void;
    logout: () => void;
  }
  

export const useAuthStore = create<AuthState>((set) => ({
    user: null,
    isAuthenticated: false,
    isLoading: false,
    login: (user: null) => set({ user }),
    logout: () => set({ user: null, isAuthenticated: false }),
}))