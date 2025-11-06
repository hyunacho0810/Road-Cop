import { useEffect, useRef, useState } from "react"
import Typography from "@/components/ui/typography"
import { dev } from "@/lib/dev"

interface CCTVSectionProps {
  cctvId?: string
  cctvKind?: string
  /**
   * @description transform-origin의 X 좌표 (기본값: 50%)
   * @example "50%" - 중앙, "30%" - 왼쪽으로, "70%" - 오른쪽으로
   */
  originX?: string
  /**
   * @description transform-origin의 Y 좌표 (기본값: 30%)
   * @example "30%" - 위쪽, "50%" - 중앙, "70%" - 아래쪽
   */
  originY?: string
  /**
   * @description iframe의 X축 이동 (translateX)
   * @example "0px" - 이동 없음, "-10%" - 왼쪽으로, "10%" - 오른쪽으로
   */
  translateX?: string
  /**
   * @description iframe의 Y축 이동 (translateY)
   * @example "0px" - 이동 없음, "-10%" - 위로, "10%" - 아래로
   */
  translateY?: string
  /**
   * @description iframe의 추가 높이 (컨테이너보다 더 크게 만들어 아래 컨텐츠도 보이도록)
   * @example "200px" - 기본값, 더 많이 이동할 경우 이 값을 증가
   */
  extraHeight?: string
}

export default function CCTVSection({
  cctvId = "",
  cctvKind = "",
  originX = "50%",
  originY = "30%",
  translateX = "0px",
  translateY = "-60px",
  extraHeight = "300px"
}: Readonly<CCTVSectionProps> = {}) {
  const cctvUrl = import.meta.env.VITE_CCTV_URL

  /**
   * @description API Key 필요 없음을 확인
   */
  dev.log("cctvId", cctvId)
  dev.log("cctvKind", cctvKind)
  const videoUrl = `${cctvUrl}?key=&cctvid=${cctvId}&kind=${cctvKind}`
  const containerRef = useRef<HTMLDivElement>(null)
  const [isFallback, setIsFallback] = useState(false)
  const [isFullscreen, setIsFullscreen] = useState(false)

  // CCTV URL이 오류 시 fallback 처리
  useEffect(() => {
    if (cctvUrl === undefined) {
      setIsFallback(true)
    } else {
      setIsFallback(false)
    }
  }, [cctvUrl])

  // 전체화면 상태 감지
  useEffect(() => {
    const handleFsChange = () => setIsFullscreen(Boolean(document.fullscreenElement))
    handleFsChange()
    document.addEventListener("fullscreenchange", handleFsChange)
    return () => document.removeEventListener("fullscreenchange", handleFsChange)
  }, [])

  return (
    <>
      <div className="px-4 py-2">
        <Typography type="h2">실시간 CCTV</Typography>
      </div>
      
      <div
        ref={containerRef}
        className={`relative w-full overflow-hidden bg-black ${isFullscreen ? "fixed inset-0 z-50" : "aspect-video"}`}
      >
        {/* iframe: 부모 크기에 맞춰 렌더링 */}
        <iframe
          title="video"
          src={videoUrl}
          className="absolute left-0 top-0 w-full"
          style={{
            height: `calc(100% + ${extraHeight})`, // 컨테이너보다 높게 설정하여 아래 컨텐츠도 보이도록
            transformOrigin: isFallback ? "50% 40%" : `${originX} ${originY}`,
            transform: `scale(1.0) translate(${translateX}, ${translateY})`
          }}
          allow="autoplay; fullscreen; picture-in-picture"
        />
      </div>
      {/* 전체화면 상태가 하단 컨텐츠 표시 */}
      {!isFullscreen && (
        <div className="p-2">
          {isFallback || cctvId === "" || cctvKind === "" ? (
            <Typography type="small" className="text-default-black">
              현재 CCTV 영상을 불러올 수 없습니다.
            </Typography>
          ) : (
            <div className="flex flex-col justify-center gap-2">
              <Typography type="small" className="font-bold text-default-black">
                경찰청 (UTIC) 제공
              </Typography>
              <Typography type="small" className="text-default-black">
                실제 상황과 30초~1분 정도 차이가 날 수 있습니다.
              </Typography>
            </div>
          )}
        </div>
      )}
    </>
  )
}
