import { useState } from "react"
import VideoNotice from "@/components/features/video-qr/VideoNotice"
import VideoQrForm from "@/components/features/video-qr/VideoQrForm"

export default function VideoQRMain() {
  const [qrToken, setQrToken] = useState("")
  const [showNotice, setShowNotice] = useState(false)

  // QR 코드 제출 핸들러
  const handleQrSubmit = (token: string) => {
    setQrToken(token)
    if (token.trim()) {
      // TODO: API 호출하여 토큰 검증 및 데이터 가져오기
      setShowNotice(true)
    } else {
      setShowNotice(false)
    }
  }

  return (
    <div className="w-full h-full flex flex-col items-center justify-center">
      {showNotice ? (
        <VideoNotice qrToken={qrToken} />
      ) : (
        <VideoQrForm onSubmit={handleQrSubmit} />
      )}
    </div>
  )
}
