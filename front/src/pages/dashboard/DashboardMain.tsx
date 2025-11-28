import { useEffect, useMemo, useState } from "react"
import { SideContent } from "@/components/common/SideContent"
import CCTVMap from "@/components/features/dashboard/CCTVMap"
import ViolationEventChart from "@/components/common/ViolationEventChart"
import SidebarToggleButton from "@/components/common/SidebarToggleButton"
import CCTVList from "@/components/features/dashboard/CCTVList"
import CCTVSection from "@/components/common/CCTVSection"
import { useCCTVList } from "@/hooks/queries/useCCTVList"
import { CCTVInfo, DashboardResponseDTO } from "@/types/dto"
import { getDashboardData } from "@/api/dashboard"
import { dev } from "@/lib/dev"
import { useDashboardSocketStore } from "@/stores/dashboardSocketStore"
import { useAuthStore } from "@/stores/authStore"
import Loading from "@/components/common/Loading"
import CCTVheatmapInfo from "@/components/features/dashboard/CCTVheatmapInfo"
import ViolationList from "@/components/features/dashboard/ViolationList"

export default function DashboardMain() {
  const [isSideContentOpen, setIsSideContentOpen] = useState(true)
  const [selectedCctvId, setSelectedCctvId] = useState<number | null>(null)
  const [dashboardData, setDashboardData] = useState<DashboardResponseDTO | null>(null)
  const { data: cctvListData, isLoading: isCctvListLoading } = useCCTVList()
  const stationId = useAuthStore.getState().station?.stationId

  // Socket store에서 실시간 데이터 가져오기
  const { connect, disconnect, todayTotal, todayByType, cctvStatus } = useDashboardSocketStore()

  // 소켓 연결
  useEffect(() => {
    if (stationId) {
      connect(stationId.toString())
    }
    return () => {
      disconnect()
    }
  }, [connect, disconnect, stationId])

  // 대시보드 데이터 조회 (초기 데이터)
  useEffect(() => {
    const fetchDashboardData = async () => {
      const dashboardData = await getDashboardData()
      dev.log("fetchDashboardData", dashboardData)
      setDashboardData(dashboardData)
    }
    fetchDashboardData()
  }, [])

  // CCTV 아이콘 클릭 핸들러
  const handleCctvIconClick = (cctvId: number) => {
    setSelectedCctvId(cctvId)
    setIsSideContentOpen(true)
  }

  // SidebarToggleButton 클릭 핸들러 (무조건 전체 위반 내역으로)
  const handleSidebarToggle = () => {
    setSelectedCctvId(null) // 전체 모드로 리셋
    setIsSideContentOpen((prev) => !prev)
  }

  // 전체 위반 현황 (초기 데이터를 베이스로 하고 Socket 업데이트 병합)
  const entireStatus = useMemo(() => {
    // 초기 데이터를 베이스로 사용
    const baseTodayByType = dashboardData?.status.todayByType ?? []
    const baseTodayTotal = dashboardData?.status.todayTotal ?? 0

    dev.log("entireStatus - 초기 데이터:", { baseTodayByType, baseTodayTotal })
    dev.log("entireStatus - Socket 데이터:", { todayByType, todayTotal })

    // Socket 업데이트가 없으면 초기 데이터 반환
    if (Object.keys(todayByType).length === 0) {
      dev.log("entireStatus - Socket 업데이트 없음, 초기 데이터 반환")
      return {
        todayByType: baseTodayByType,
        todayTotal: baseTodayTotal
      }
    }

    // 초기 데이터의 타입별 count를 Map으로 변환
    const baseByTypeMap = new Map(baseTodayByType.map((item) => [item.typeCode, { ...item }]))

    dev.log("entireStatus - 초기 데이터 Map:", Array.from(baseByTypeMap.entries()))

    // Socket 업데이트를 병합 (같은 타입이면 업데이트, 없으면 추가)
    for (const [typeCode, socketItem] of Object.entries(todayByType)) {
      dev.log(`entireStatus - Socket 업데이트 병합: ${typeCode}`, socketItem)
      baseByTypeMap.set(typeCode, {
        typeCode,
        typeName: socketItem.typeName,
        count: socketItem.count
      })
    }

    // Map을 배열로 변환
    const mergedTodayByType = Array.from(baseByTypeMap.values())

    dev.log("entireStatus - 병합된 타입:", mergedTodayByType)

    // todayTotal 계산:
    // 1. Socket의 todayTotal이 0보다 크면 우선 사용 (서버에서 전체 합계를 보내주는 경우)
    // 2. 초기 데이터가 0건이고 Socket 데이터가 있으면 Socket의 todayTotal 사용 (초기 렌더링 문제 해결)
    // 3. 그 외에는 병합된 todayByType의 총합을 계산하거나 초기 데이터의 합계 사용
    let mergedTodayTotal: number
    if (todayTotal > 0) {
      // Socket에서 전체 합계를 보내주는 경우
      mergedTodayTotal = todayTotal
    } else if (baseTodayTotal === 0 && mergedTodayByType.length > 0) {
      // 초기 데이터가 0건이고 Socket 데이터가 있는 경우: 병합된 데이터의 총합 계산
      mergedTodayTotal = mergedTodayByType.reduce((sum, item) => sum + item.count, 0)
    } else {
      // 그 외에는 초기 데이터의 합계 사용
      mergedTodayTotal = baseTodayTotal
    }

    dev.log("entireStatus - 최종 결과:", { mergedTodayByType, mergedTodayTotal })

    return {
      todayByType: mergedTodayByType,
      todayTotal: mergedTodayTotal
    }
  }, [todayTotal, todayByType, dashboardData])

  // CCTV 목록 데이터 (초기 데이터를 베이스로 하고 Socket 업데이트 병합)
  const mergedCctvList = useMemo(() => {
    if (!cctvListData) return []

    return cctvListData.map((cctv) => {
      const socketCctvStatus = cctvStatus[cctv.id]

      // Socket 업데이트가 없으면 초기 데이터 그대로 반환
      if (!socketCctvStatus) {
        return cctv
      }

      // 초기 CCTV 데이터의 byType을 베이스로 사용
      const baseByType = cctv.byType ?? []

      // 초기 데이터의 타입별 count를 Map으로 변환
      const baseByTypeMap = new Map(baseByType.map((item) => [item.typeCode, { ...item }]))

      // Socket 업데이트를 병합 (같은 타입이면 업데이트, 없으면 추가)
      for (const [typeCode, socketItem] of Object.entries(socketCctvStatus.byType)) {
        baseByTypeMap.set(typeCode, {
          typeCode,
          typeName: socketItem.typeName,
          count: socketItem.count
        })
      }

      // Map을 배열로 변환
      const mergedByType = Array.from(baseByTypeMap.values())

      // total은 Socket의 값 사용 (서버에서 전체 합계를 보내주는 경우)
      return {
        ...cctv,
        total: socketCctvStatus.total,
        byType: mergedByType
      }
    })
  }, [cctvListData, cctvStatus])

  // 선택된 CCTV 정보 (socket 데이터 포함)
  const selectedCctv = selectedCctvId ? mergedCctvList.find((cctv: CCTVInfo) => cctv.id === selectedCctvId) : null

  // 로딩 중인 경우
  if (isCctvListLoading) {
    return <Loading />
  }

  return (
    <div className="page-body has-header">
      <div className="relative w-full h-full">
        {/* 지도 */}
        <CCTVMap cctvList={mergedCctvList} selectedCctvId={selectedCctvId} onCctvClick={handleCctvIconClick} />

        {/* CCTV 히트맵 정보 */}
        <div className="absolute left-4 top-4 z-10">
          <CCTVheatmapInfo />
        </div>

        {/* 대시보드 */}
        <SideContent
          open={isSideContentOpen}
          onOpenChange={setIsSideContentOpen}
          title={selectedCctv ? `${selectedCctv.name}` : "실시간 전체 위반 현황"}
          overlay={false}
          noPortal={true}
          widthClass={selectedCctvId ? "w-[600px] sm:w-[70vw]" : "w-[320px] sm:w-[400px]"}
        >
          {selectedCctvId ? (
            // ========================== CCTV 상세 정보 모드
            <div className="flex flex-col gap-2 h-full overflow-y-auto">
              {/* 상단: CCTVSection과 ViolationEventChart를 가로로 배치 (작은 화면에서는 세로) */}
              <div className="flex flex-col md:flex-row gap-2">
                <div className="flex-4">
                <CCTVSection cctvUrl={selectedCctv?.externalUrl} />
                </div>
                <div className="flex-5">
                <ViolationEventChart
                  type="cctv"
                  todayByType={selectedCctv?.byType ?? []}
                  total={selectedCctv?.total ?? 0}
                />
                </div>
              </div>
              {/* 하단: ViolationList */}
              <div className="my-2">
                <ViolationList cctvId={selectedCctvId} />
              </div>
            </div>
          ) : (
            // ========================== 전체 위반 현황 모드
            <>
              <ViolationEventChart
                type="entire"
                todayByType={entireStatus.todayByType}
                todayTotal={entireStatus.todayTotal}
              />
              <CCTVList cctvList={mergedCctvList} onCctvClick={handleCctvIconClick} />
            </>
          )}
        </SideContent>
        {!isSideContentOpen && <SidebarToggleButton open={isSideContentOpen} onToggle={handleSidebarToggle} />}
      </div>
    </div>
  )
}
