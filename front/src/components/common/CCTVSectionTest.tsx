import { useEffect, useRef, useState } from "react"
import Typography from "@/components/ui/typography"

const BASE_W = 700
const BASE_H = 400

export default function CCTVSection() {
  const cctvUrl = import.meta.env.VITE_CCTV_URL

  /**
   * @description API Key 필요 없음을 확인
   */

  const videoUrl = `${cctvUrl}?key=&cctvid=L933098&kind=KB`
  const wrapperRef = useRef<HTMLDivElement>(null)
  const [scale, setScale] = useState(1)
  const [isFallback, setIsFallback] = useState(false)
  const [isFullscreen, setIsFullscreen] = useState(false)

  // 너비 기준 스케일
  useEffect(() => {
    const el = wrapperRef.current
    if (!el) return
    const ro = new ResizeObserver(() => {
      const w = el.clientWidth
      setScale(w / BASE_W) // 너비 기준 스케일
    })
    ro.observe(el)
    return () => ro.disconnect()
  }, [])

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

  // 전체화면 모드에 따라 iframe 스타일 변경
  const nonFullscreenIframeClass = `absolute left-1/2 top-1/2 w-full h-full -translate-x-1/2 -translate-y-1/2 border-0 ${
    isFallback ? "origin-[50%_40%] scale-[1.9]" : "origin-[50%_30%] scale-[1.8]"
  }`
  const fullscreenIframeClass = "absolute inset-0 w-full h-full scale-100 origin-center border-0"
  const iframeClass = isFullscreen ? fullscreenIframeClass : nonFullscreenIframeClass

  return (
    <div className="section min-w-[50vw] overflow-hidden">
      <div className="min-w-[50vw]">
        {/* 반응형 래퍼: 스케일에 맞춰 자체 높이를 예약해 오버플로 방지 */}
        <div
          ref={wrapperRef}
          className={`${isFullscreen ? "absolute inset-0 w-full h-full" : "w-full max-w-[1100px] mx-auto relative"}`}
          style={isFullscreen ? undefined : { height: BASE_H * scale }}
        >
          {/* 고정 캔버스(절대 배치) */}
          <div
            className={`${
              isFullscreen
                ? "absolute inset-0"
                : "absolute left-1/2 top-0 -translate-x-1/2 overflow-hidden rounded-lg border"
            }`}
            style={
              isFullscreen
                ? undefined
                : {
                    width: BASE_W,
                    height: BASE_H,
                    transform: `scale(${scale})`,
                    transformOrigin: "center top"
                  }
            }
          >
            {/* 동일 iframe 요소, 모드에 따라 스타일만 변경 */}
            <iframe
              title="video"
              src={videoUrl}
              className={iframeClass}
              allow="autoplay; fullscreen; picture-in-picture"
            />
          </div>
        </div>
        {!isFullscreen && (
          <div>
            {isFallback ? <Typography type="small">현재 CCTV 영상을 불러올 수 없습니다.</Typography> : (
              <div className="flex flex-row justify-between p-2">
                <Typography type="small" className="font-bold">
                  경찰청 (UTIC) 제공
                </Typography>
                <Typography type="small"> 실제 상황과 30초~1분 정도 차이가 날 수 있습니다.</Typography>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
