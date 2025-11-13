import client from "@/api/client"
import { dev } from "@/lib/dev"
import { DashboardResponseDTO } from "@/types/dto"

// 대시보드 데이터 조회 API
export async function getDashboardData() {
  const response = await client.get("/dashboard/")

  dev.log("getDashboardData response", response)
  if (response.status !== 200) {
    throw new Error(response.data.error.message)
  }

  const data = response?.data?.data as DashboardResponseDTO

  return data
}
