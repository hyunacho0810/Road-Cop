import client from "@/api/client"
import { dev } from "@/lib/dev"
import { ViolationListRequestDTO, ViolationListResponseDTO } from "@/types/dto"

// 비정상주행 이벤트 목록 조회
export async function getViolations(request: ViolationListRequestDTO) {
  dev.log("getViolations request", request)
  const { cctvId, page, size } = request
  const response = await client.get(`/violations?cctvId=${cctvId}&page=${page}&size=${size}`)

  dev.log("getViolations response", response)
  if (response.status !== 200) {
    throw new Error(response.data.error.message)
  }

  const data = response?.data?.data as ViolationListResponseDTO

  return data
}
