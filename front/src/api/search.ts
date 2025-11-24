import { dev } from "@/lib/dev"
import client from "./client"
import { NoticeDetailResponseDTO } from "@/types/dto"

export async function getViolationNoticeBySearch(noticeNumber: string) {
  const response = await client.get(`/violations/search?noticeNumber=${noticeNumber}`)
  dev.log("경찰서 입장에서 보는 notice response", response)
  if (response.status !== 200) {
    throw new Error(response.data.error.message)
  }

  const data = response?.data?.data as NoticeDetailResponseDTO
  return data
}