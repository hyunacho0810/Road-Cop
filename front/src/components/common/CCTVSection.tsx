import { useEffect, useState } from "react"
import Typography from "@/components/ui/typography"

interface CCTVSectionProps {
  cctvUrl?: string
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
  cctvUrl, 
  originX = "50%",
  originY = "25%",
  translateX = "0px",
  extraHeight = "300px"
}: Readonly<CCTVSectionProps> = {}) {

  const [isFullscreen, setIsFullscreen] = useState(false)
  
  // BASE_SCALE 상수 정의
  const BASE_SCALE = 1.4
  const [scale, setScale] = useState(BASE_SCALE)
  const [translateY, setTranslateY] = useState("-30px")

  // cctvUrl이 없으면 기본 비디오 파일 사용
  const videoUrl = cctvUrl && cctvUrl.trim() !== "" ? cctvUrl : "./sample/ai_cctv.mp4"
  
  // 기본 비디오 파일인지 확인
  const isDefaultVideo = videoUrl === "./sample/ai_cctv.mp4"
  
  // 기본 비디오 파일일 때 object-position 설정 (아래쪽 정렬)
  const objectPosition = `${originX} bottom`

  // 반응형 scale 조정 (iframe용, 기본 비디오가 아닐 때만)
  useEffect(() => {
    if (isDefaultVideo) return // video 태그는 scale 불필요
    const updateScale = () => {
      const width = window.innerWidth

      // 화면 크기에 따른 scale 조정
      let responsiveScale: number
      let responsiveTranslateY: string
      if (width < 640) {
        responsiveScale = BASE_SCALE * 1.3
        responsiveTranslateY = "10px"
      } else if (width < 768) {
        responsiveScale = BASE_SCALE * 0.8
        responsiveTranslateY = "-30px"
      } else if (width >= 768 && width < 1024) {
        // 768px ~ 1023px (태블릿) - 768px 포함
        responsiveScale = BASE_SCALE * 0.7
        responsiveTranslateY = "-80px"
      } else if (width < 1280) {
        responsiveScale = BASE_SCALE
        responsiveTranslateY = "-60px"
      } else {
        responsiveScale = BASE_SCALE * 1.6
        responsiveTranslateY = "10px"
      }

      setScale(responsiveScale)
      setTranslateY(responsiveTranslateY)
    }

    updateScale()
    window.addEventListener("resize", updateScale)
    return () => window.removeEventListener("resize", updateScale)
  }, [isDefaultVideo])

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
        className={`relative w-full overflow-hidden bg-black ${isFullscreen ? "fixed inset-0 z-50" : "aspect-video"}`}
      >
        {/* 기본 비디오 파일일 때는 video 태그 사용 (소리 끔, 재생 바 숨김) */}
        {isDefaultVideo ? (
          <video
            title="video"
            src={videoUrl}
            autoPlay
            loop
            muted
            playsInline
            className="absolute left-0 top-0 w-full h-full"
            style={{
              objectFit: "cover",
              objectPosition: objectPosition
            }}
          />
        ) : (
          /* iframe: 부모 크기에 맞춰 렌더링 */
          <iframe
            title="video"
            src={videoUrl}
            className="absolute left-0 top-0 w-full"
            style={{
              height: `calc(100% + ${extraHeight})`, // 컨테이너보다 높게 설정하여 아래 컨텐츠도 보이도록
              transformOrigin: `${originX} ${originY}`,
              transform: `scale(${scale}) translate(${translateX}, ${translateY})`
            }}
            allow="autoplay; fullscreen; picture-in-picture"
          />
        )}
      </div>
      {/* 전체화면 상태가 하단 컨텐츠 표시 */}
      {!isFullscreen && (
        <div className="p-2">
          <div className="flex flex-col justify-center gap-2">
            <Typography type="small" className="font-bold text-default-black">
              경찰청 (UTIC) 제공
            </Typography>
            <Typography type="small" className="text-default-black">
              실제 상황과 30초~1분 정도 차이가 날 수 있습니다.
            </Typography>
          </div>
        </div>
      )}
    </>
  )
}
