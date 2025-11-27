import { dev } from "@/lib/dev"
import client from "./client"
import { VideoQRRequestDTO, VideoQRResponseDTO } from "@/types/dto"

export async function getVideoQRNotice(request: VideoQRRequestDTO) {
  const { noticeId, qrToken } = request
  const response = await client.get(`notices/${noticeId}/qr`, {
    headers: {
      "X-QR-Token": qrToken,
    },
  })
  dev.log("위반인 입장에서서 보는 notice response", response)
  if (response.status !== 200) {
    throw new Error(response.data.error.message)
  }

  const data = response?.data?.data as VideoQRResponseDTO
  return data
}