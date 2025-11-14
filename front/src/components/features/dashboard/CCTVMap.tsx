import { CustomOverlayMap, Map } from "react-kakao-maps-sdk"
import useKakaoLoader from "@/hooks/useKakaoLoader"
import { useEffect, useRef, useState } from "react"
import { Video } from "lucide-react"
import { getCCTVIcon } from "@/utils/getCCTVIcon"
import { Tooltip, TooltipContent, TooltipTrigger } from "@/components/ui/tooltip"
import { CCTVInfo } from "@/types/dto"
// import { CCTVListDataProps } from "@/mocks/data/CCTV"

/**
 * @description 카카오맵 라이브러리 사용
 *
 * @see {@link https://react-kakao-maps-sdk.jaeseokim.dev/}
 * @see {@link https://apis.map.kakao.com/web/sample/mapRelayout/}
 */

interface CCTVMapProps {
  cctvList: CCTVInfo[]
  selectedCctvId?: number | null
  onCctvClick?: (cctvId: number) => void
}

export default function CCTVMap({ cctvList, selectedCctvId, onCctvClick }: Readonly<CCTVMapProps>) {
  useKakaoLoader()
  const mapRef = useRef<kakao.maps.Map | null>(null)
  const zoomHandlerRef = useRef<(() => void) | null>(null)

  // CCTV 영역에 맞는 초기 level 계산
  const calculateOptimalLevel = (): number => {
    if (cctvList.length === 0) return 4

    const swLat = Math.min(...cctvList.map((cctv) => cctv.yCoord))
    const swLng = Math.min(...cctvList.map((cctv) => cctv.xCoord))
    const neLat = Math.max(...cctvList.map((cctv) => cctv.yCoord))
    const neLng = Math.max(...cctvList.map((cctv) => cctv.xCoord))

    // 경도와 위도 차이 계산
    const latDiff = neLat - swLat
    const lngDiff = neLng - swLng
    const maxDiff = Math.max(latDiff, lngDiff)

    // 차이에 따라 적절한 level 계산 (경험적 공식)
    // level이 높을수록(숫자가 클수록) 더 넓은 범위를 보여줌
    // 서울 지역 CCTV 데이터에 맞게 조정
    if (maxDiff > 0.15) return 8
    if (maxDiff > 0.08) return 7
    if (maxDiff > 0.04) return 6
    if (maxDiff > 0.02) return 5
    if (maxDiff > 0.01) return 4
    return 2
  }

  const [mapLevel, setMapLevel] = useState(calculateOptimalLevel())
  const isInitializedRef = useRef(false)

  // 지도 인스턴스 생성 및 확대/축소 이벤트 리스너 등록
  const handleMapCreated = (map: kakao.maps.Map) => {
    mapRef.current = map

    // 초기 진입 시 현재 지도 레벨만 상태에 동기화 (중복 계산/설정 제거)
    if (!isInitializedRef.current) {
      setMapLevel(map.getLevel())
      isInitializedRef.current = true
    }

    map.relayout()

    // 확대/축소 이벤트 핸들러
    const handleZoomChanged = () => {
      const level = map.getLevel()
      setMapLevel(level)
    }

    // 이벤트 리스너 등록 (중복 방지)
    if (zoomHandlerRef.current) {
      kakao.maps.event.removeListener(map, "zoom_changed", zoomHandlerRef.current)
    }

    zoomHandlerRef.current = handleZoomChanged
    kakao.maps.event.addListener(map, "zoom_changed", handleZoomChanged)
  }


  // CCTV 클릭 이벤트 핸들러
  const handleCCTVClick = (cctvId: number) => {
    onCctvClick?.(cctvId)
  }

  // body와 html 스크롤바 숨기기
  useEffect(() => {
    const originalBodyOverflow = document.body.style.overflow
    const originalHtmlOverflow = document.documentElement.style.overflow

    document.body.style.overflow = "hidden"
    document.documentElement.style.overflow = "hidden"

    return () => {
      document.body.style.overflow = originalBodyOverflow
      document.documentElement.style.overflow = originalHtmlOverflow
    }
  }, [])

  // 컴포넌트 언마운트 시 이벤트 리스너 정리
  useEffect(() => {
    return () => {
      const map = mapRef.current
      const handler = zoomHandlerRef.current
      if (map && handler) {
        kakao.maps.event.removeListener(map, "zoom_changed", handler)
      }
    }
  }, [])

  // 확대 레벨에 따른 아이콘 크기 계산 (레벨이 낮을수록(확대될수록) 크게)
  // 레벨 1: 40px, 레벨 14: 20px
  const iconSize = Math.max(20, 30 - (mapLevel - 1) * 1.5)
  const padding = Math.max(6, 5 - (mapLevel - 1) * 0.5)


  // 선택된 CCTV로 지도 중심 이동
  useEffect(() => {
    if (selectedCctvId && mapRef.current) {
      const selectedCctv = cctvList.find((cctv) => cctv.id === selectedCctvId)
      if (selectedCctv) {
        const moveLatLon = new kakao.maps.LatLng(selectedCctv.yCoord, selectedCctv.xCoord)
        mapRef.current.setCenter(moveLatLon)
        // 선택된 CCTV를 더 잘 보이도록 레벨 5로 설정
        mapRef.current.setLevel(5)
      }
    }
  }, [selectedCctvId, cctvList])

  // 지도 중심 좌표 계산 (모든 CCTV의 평균 위치)
  const centerLat = cctvList.reduce((sum, cctv) => sum + cctv.yCoord, 0) / cctvList.length
  const centerLng = cctvList.reduce((sum, cctv) => sum + cctv.xCoord, 0) / cctvList.length

  return (
    <Map
      id="map"
      center={{
        // 지도의 중심좌표
        lat: centerLat,
        lng: centerLng
      }}
      style={{
        width: "100vw",
        height: "100vh"
      }}
      level={mapLevel} // 지도의 확대 레벨 (CCTV 영역에 맞게 자동 조정됨)
      minLevel={12}
      onCreate={handleMapCreated}
    >
      {/* CCTV 아이콘 오버레이 */}
      {cctvList.map((cctv) => {
        const heatmapLevel = getCCTVIcon(cctv.total)
        const isSelected = selectedCctvId === cctv.id

        return (
          <CustomOverlayMap key={cctv.id} position={{ lat: cctv.yCoord, lng: cctv.xCoord }}>
            <Tooltip open={isSelected ? true : undefined} >
              <TooltipTrigger asChild>
                <button
                  className="flex items-center justify-center rounded-full border border-[1.5px] border-foreground shadow-lg"
                  style={{
                    backgroundColor: heatmapLevel?.color,
                    padding: `${padding}px`
                  }}
                  onClick={() => {
                    handleCCTVClick(cctv.id)
                  }}
                >
                  <Video className="text-default-black" size={iconSize} strokeWidth={2} />
                </button>
              </TooltipTrigger>
              <TooltipContent noPortal={true}>
                <p>{cctv.name}</p>
              </TooltipContent>
            </Tooltip>
          </CustomOverlayMap>
        )
      })}
    </Map>
  )
}
