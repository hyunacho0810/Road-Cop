import client from "@/api/client"
import { dev } from "@/lib/dev"
import { useAuthStore } from "@/stores/authStore"
import { LoginRequestDTO, LoginResponseDTO } from "@/types/dto"

// 로그인 API
export async function login(payload: LoginRequestDTO) {
  const response = await client.post("/auth/login", payload)
  dev.log("login response", response)
  const data = response?.data?.data
  const result = LoginResponseDTO.parse(data)

  const { login: setAuth } = useAuthStore.getState()
  setAuth(result.accessToken, result.refreshToken, result.station)

  return result
}

// 로그아웃 API
export async function logout() {
  const response = await client.post("/auth/logout")
  dev.log("logout response", response)
  if (response.status === 200) {
    const { logout } = useAuthStore.getState()
    logout("/login")
  }
}