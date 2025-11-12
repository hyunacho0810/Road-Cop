import { useEffect, useMemo, useState } from "react"
import { SideContent } from "@/components/common/SideContent"
import CCTVMap from "@/components/features/dashboard/CCTVMap"
import ViolationEventChart from "@/components/common/ViolationEventChart"
import SidebarToggleButton from "@/components/common/SidebarToggleButton"
import CCTVList from "@/components/features/dashboard/CCTVList"
import CCTVSection from "@/components/common/CCTVSection"
import { Separator } from "@/components/ui/separator"
import { Button } from "@/components/ui/button"
import { useNavigate } from "react-router-dom"
import { useCCTVList } from "@/hooks/queries/useCCTVList"
import { CCTVInfo, DashboardResponseDTO } from "@/types/dto"
import { getDashboardData } from "@/api/dashboard"
import { dev } from "@/lib/dev"
import { useDashboardSocketStore } from "@/stores/dashboardSocketStore"
import { useAuthStore } from "@/stores/authStore"
import Loading from "@/components/common/Loading"

export default function DashboardMain() {
  const navigate = useNavigate()
  const [isSideContentOpen, setIsSideContentOpen] = useState(true)
  const [selectedCctvId, setSelectedCctvId] = useState<number | null>(null)
  const [dashboardData, setDashboardData] = useState<DashboardResponseDTO | null>(null)
  const { data: cctvListData, isLoading: isCctvListLoading } = useCCTVList()
  const stationId = useAuthStore.getState().station?.stationId

  // 소켓 연결
  const { connect } = useDashboardSocketStore()
  useEffect(() => {
    if (stationId) {
      connect(stationId.toString())
    }
  }, [connect, stationId])

  // 대시보드 데이터 조회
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

  // 자세히 보기 버튼 클릭 핸들러
  const handleDetailClick = (cctvId: number) => {
    navigate(`/dashboard/violations/${cctvId}`)
  }

  // 선택된 CCTV 정보
  const selectedCctv = selectedCctvId ? cctvListData?.find((cctv: CCTVInfo) => cctv.id === selectedCctvId) : null

  const entireStatus = useMemo(
    () => ({
      todayByType: dashboardData?.status.todayByType ?? [],
      todayTotal: dashboardData?.status.todayTotal ?? 0
    }),
    [dashboardData]
  )

  // 로딩 중인 경우
  if (isCctvListLoading) {
    return <Loading />
  }

  return (
    <div className="page-body has-header">
      <div className="relative w-full h-full">
        {/* 지도 */}
        <CCTVMap cctvList={cctvListData ?? []} selectedCctvId={selectedCctvId} onCctvClick={handleCctvIconClick} />

        {/* 대시보드 */}
        <SideContent
          open={isSideContentOpen}
          onOpenChange={setIsSideContentOpen}
          title={selectedCctv ? `${selectedCctv.name}` : "실시간 전체 위반 현황"}
          overlay={false}
          noPortal={true}
        >
          {selectedCctvId ? (
            // ========================== CCTV 상세 정보 모드
            <>
              <CCTVSection cctvUrl={selectedCctv?.externalUrl} />
              <Separator className="my-2" />
              <ViolationEventChart
                type="cctv"
                todayByType={selectedCctv?.byType ?? []}
                total={selectedCctv?.total ?? 0}
              />
              <div className="flex justify-center p-4">
                <Button variant="outline" size="sm" className="w-80" onClick={() => handleDetailClick(selectedCctvId)}>
                  자세히 보기
                </Button>
              </div>
            </>
          ) : (
            // ========================== 전체 위반 현황 모드
            <>
              <ViolationEventChart
                type="entire"
                todayByType={entireStatus.todayByType}
                todayTotal={entireStatus.todayTotal}
              />
              <CCTVList cctvList={cctvListData ?? []} onCctvClick={handleCctvIconClick} />
            </>
          )}
        </SideContent>
        {!isSideContentOpen && <SidebarToggleButton open={isSideContentOpen} onToggle={handleSidebarToggle} />}
      </div>
    </div>
  )
}
