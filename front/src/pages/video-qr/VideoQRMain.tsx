import { useMemo, useRef, useState } from "react"
import VideoNotice from "@/components/features/video-qr/VideoNotice"
import VideoQrForm from "@/components/features/video-qr/VideoQrForm"
import { getVideoQRNotice } from "@/api/video_qr"
import { dev } from "@/lib/dev"
import { VideoQRResponseDTO } from "@/types/dto"
import Loading from "@/components/common/Loading"
import { useParams } from "react-router-dom"

export default function VideoQRMain() {
  const [showResult, setShowResult] = useState(false)
  const [videoQrData, setVideoQrData] = useState<VideoQRResponseDTO | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const lastQrTokenRef = useRef<string | null>(null)
  const { noticeId } = useParams<{ noticeId: string }>()
  const noticeIdNumber = Number(noticeId)

  // QR 코드 제출 핸들러
  const handleQrSubmit = (token: string) => {
    const trimmed = token.trim()
    if (trimmed === lastQrTokenRef.current) {
      return
    }
    if (trimmed) {
      lastQrTokenRef.current = trimmed
      setIsLoading(true)
      setShowResult(true)
      setVideoQrData(null)

      // 1초 동안 로딩 상태 유지
      const startAt = performance.now()
  
      // 요청 
      getVideoQRNotice({ noticeId: noticeIdNumber, qrToken: trimmed })
        .then((data) => setVideoQrData(data))
        .catch((error) => {
          dev.error(error.message)
          setVideoQrData(null)
        })
        .finally(() => {
          // 요청 완료 후 1초 동안 로딩 상태 유지 
          const elapsed = performance.now() - startAt
          const remaining = Math.max(0, 1000 - elapsed)
          const finishLoading = () => {
            if (lastQrTokenRef.current === trimmed) {
              setIsLoading(false)
            }
          }

          if (remaining === 0) {
            finishLoading()
          } else {
            globalThis.setTimeout(finishLoading, remaining)
          }
        })
    } else {
      setShowResult(false)
      setVideoQrData(null)
      lastQrTokenRef.current = null
    }
  }

  // 결과 컴포넌트 렌더링
  const resultContent = useMemo(() => {
    // 결과가 없으면 null 반환
    if (!showResult) {
      return null
    }
    // 영상 정보가 있으면 영상 컴포넌트 렌더링
    if (videoQrData) {
      return <VideoNotice videoQrData={videoQrData} />
    }
  }, [showResult, videoQrData])

  // 영상 정보가 없으면 검색 폼 렌더링
  const isNotFound = useMemo(() => showResult && !videoQrData, [showResult, videoQrData])

  return (
    <div className="w-full h-full flex flex-col items-center justify-center gap-6 py-8">
      {isLoading ? (
        <Loading type="white" />
      ) : (
          <>
            {videoQrData ? null : <VideoQrForm onSubmit={handleQrSubmit} isNotFound={isNotFound} />}
            {resultContent}
          </>
      )}
    </div>
  )
}
