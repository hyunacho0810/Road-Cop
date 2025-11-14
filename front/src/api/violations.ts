import client from "@/api/client"
import { dev } from "@/lib/dev"
import { ViolationDetailRequestDTO, ViolationDetailResponseDTO, ViolationListRequestDTO, ViolationListResponseDTO } from "@/types/dto"

// 비정상주행 이벤트 목록 조회
export async function getViolations(request: ViolationListRequestDTO) {
  dev.log("getViolations request", request)
  const { cctvId, page, size } = request
  const response = await client.get(`/violations/?cctvId=${cctvId}&page=${page}&size=${size}`)

  dev.log("getViolations response", response)
  if (response.status !== 200) {
    throw new Error(response.data.error.message)
  }

  const data = response?.data?.data as ViolationListResponseDTO

  return data
}


// 비정상 주행 이벤트 목록 상세 조회
export async function getViolationDetail(request: ViolationDetailRequestDTO) {
  dev.log("getViolationDetail request 정보", request)
  const { violationId } = request
  const response = await client.get(`/violations/${violationId}`)

  dev.log("getViolationDetail response 정보", response)
  if (response.status !== 200) {
    throw new Error(response.data.error.message)
  }

  const data = response?.data?.data as ViolationDetailResponseDTO

  return data
}